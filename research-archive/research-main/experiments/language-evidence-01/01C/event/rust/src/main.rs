//! 01C R3 event pipeline — Rust reference implementation.
//!
//! Contract: stages left to right over Pipe{rec, payload}; filter resolves
//! fields top-level then payload (missing -> false); map emits
//! {target: payload[target]}; group keys from payload, first-appearance
//! order, aggs count/sum/min/max (non-numeric sum -> 0, min/max ignored);
//! sort stable by top-level-then-payload key asc/desc.

use serde::Deserialize;
use serde_json::{Map, Value};

#[derive(Deserialize)]
struct Stage {
    stage: String,
    // filter
    #[serde(default, flatten)]
    cond: CondOpts,
    // map
    target: Option<String>,
    // group
    key: Option<String>,
    aggs: Option<Vec<Agg>>,
    // sort
    by: Option<String>,
    dir: Option<String>,
}

#[derive(Default, Deserialize)]
struct CondOpts {
    field: Option<String>,
    op: Option<String>,
    value: Option<Value>,
}

#[derive(Deserialize)]
struct Agg {
    op: String,
    field: Option<String>,
}

#[derive(Deserialize)]
struct Input {
    events: Vec<Value>,
    pipeline: Vec<Stage>,
}

#[derive(Deserialize)]
struct Case {
    id: String,
    input: Input,
    expected: Value,
}

struct Pipe {
    rec: Vec<Value>,
    payload: Vec<Value>,
}

#[derive(Default)]
struct GroupAcc {
    key: Value,
    count: f64,
    sum: f64,
    min: Option<Value>,
    max: Option<Value>,
}

fn scalar_eq(a: &Value, b: &Value) -> bool {
    match (a, b) {
        (Value::Number(x), Value::Number(y)) => x == y,
        (Value::String(x), Value::String(y)) => x == y,
        (Value::Bool(x), Value::Bool(y)) => x == y,
        _ => false,
    }
}

fn num_cmp(op: &str, a: &Value, b: &Value) -> bool {
    let (Some(x), Some(y)) = (a.as_f64(), b.as_f64()) else {
        return false;
    };
    match op {
        "gt" => x > y,
        "gte" => x >= y,
        "lt" => x < y,
        "lte" => x <= y,
        _ => false,
    }
}

fn eval_op(op: &str, v: &Value, w: &Value) -> bool {
    match op {
        "eq" => scalar_eq(v, w),
        "ne" => !scalar_eq(v, w),
        "gt" | "gte" | "lt" | "lte" => num_cmp(op, v, w),
        "in" => w
            .as_array()
            .map(|xs| xs.iter().any(|x| scalar_eq(v, x)))
            .unwrap_or(false),
        _ => false,
    }
}

fn field_lookup(ev: &Map<String, Value>, pl: &Map<String, Value>, f: &str) -> Option<Value> {
    ev.get(f).or_else(|| pl.get(f)).cloned()
}

fn cond_match(stage: &Stage, ev: &Value, pl: &Value) -> bool {
    let (Some(field), Some(op), Some(value)) = (
        stage.cond.field.as_ref(),
        stage.cond.op.as_ref(),
        stage.cond.value.as_ref(),
    ) else {
        return false;
    };
    let Some(ev) = ev.as_object() else { return false };
    let Some(pl) = pl.as_object() else { return false };
    let Some(v) = field_lookup(ev, pl, field) else {
        return false;
    };
    eval_op(op, &v, value)
}

fn num_or_zero(pl: &Value, field: &str) -> f64 {
    pl.as_object()
        .and_then(|o| o.get(field))
        .and_then(Value::as_f64)
        .unwrap_or(0.0)
}

fn stage_filter(pipe: Pipe, stage: &Stage) -> Pipe {
    let mut nr = Vec::new();
    let mut np = Vec::new();
    for (r, p) in pipe.rec.into_iter().zip(pipe.payload) {
        if cond_match(stage, &r, &p) {
            nr.push(r);
            np.push(p);
        }
    }
    Pipe { rec: nr, payload: np }
}

fn stage_map(pipe: Pipe, target: &str) -> Pipe {
    let nr = pipe
        .payload
        .iter()
        .map(|p| {
            let mut m = Map::new();
            m.insert(
                target.to_string(),
                p.as_object()
                    .and_then(|o| o.get(target))
                    .cloned()
                    .unwrap_or(Value::Null),
            );
            Value::Object(m)
        })
        .collect();
    Pipe {
        rec: nr,
        payload: pipe.payload,
    }
}

fn acc_min(acc: &mut GroupAcc, pl: &Value, field: &str) {
    let Some(v) = pl.as_object().and_then(|o| o.get(field)) else {
        return;
    };
    if v.as_f64().is_none() {
        return;
    }
    match &acc.min {
        None => acc.min = Some(v.clone()),
        Some(m) if v.as_f64().unwrap() < m.as_f64().unwrap() => acc.min = Some(v.clone()),
        _ => {}
    }
}

fn acc_max(acc: &mut GroupAcc, pl: &Value, field: &str) {
    let Some(v) = pl.as_object().and_then(|o| o.get(field)) else {
        return;
    };
    if v.as_f64().is_none() {
        return;
    }
    match &acc.max {
        None => acc.max = Some(v.clone()),
        Some(m) if v.as_f64().unwrap() > m.as_f64().unwrap() => acc.max = Some(v.clone()),
        _ => {}
    }
}

fn apply_aggs(acc: &mut GroupAcc, pl: &Value, aggs: &[Agg]) {
    for a in aggs {
        match a.op.as_str() {
            "count" => acc.count += 1.0,
            "sum" => acc.sum += num_or_zero(pl, a.field.as_deref().unwrap_or("")),
            "min" => acc_min(acc, pl, a.field.as_deref().unwrap_or("")),
            "max" => acc_max(acc, pl, a.field.as_deref().unwrap_or("")),
            _ => {}
        }
    }
}

fn stage_group(pipe: Pipe, key: &str, aggs: &[Agg]) -> Pipe {
    let mut groups: Vec<GroupAcc> = Vec::new();
    for p in &pipe.payload {
        let kv = p
            .as_object()
            .and_then(|o| o.get(key))
            .cloned()
            .unwrap_or(Value::Null);
        let idx = groups
            .iter()
            .position(|g| g.key == kv)
            .unwrap_or_else(|| {
                groups.push(GroupAcc {
                    key: kv.clone(),
                    ..Default::default()
                });
                groups.len() - 1
            });
        apply_aggs(&mut groups[idx], p, aggs);
    }
    let rec: Vec<Value> = groups
        .iter()
        .map(|g| {
            let mut m = Map::new();
            m.insert("key".to_string(), g.key.clone());
            for a in aggs {
                let v = match a.op.as_str() {
                    "count" => Value::from(g.count as i64),
                    "sum" => Value::from(g.sum as i64),
                    "min" => g.min.clone().unwrap_or(Value::Null),
                    "max" => g.max.clone().unwrap_or(Value::Null),
                    _ => Value::Null,
                };
                m.insert(a.op.clone(), v);
            }
            Value::Object(m)
        })
        .collect();
    Pipe { rec: rec.clone(), payload: rec }
}

fn sort_key(r: &Value, p: &Value, by: &str) -> Value {
    r.as_object()
        .and_then(|o| o.get(by))
        .or_else(|| p.as_object().and_then(|o| o.get(by)))
        .cloned()
        .unwrap_or(Value::Null)
}

fn key_gt(a: &Value, b: &Value) -> bool {
    match (a.as_f64(), b.as_f64()) {
        (Some(x), Some(y)) => x > y,
        _ => match (a.as_str(), b.as_str()) {
            (Some(x), Some(y)) => x > y,
            _ => false,
        },
    }
}

fn key_lt(a: &Value, b: &Value) -> bool {
    match (a.as_f64(), b.as_f64()) {
        (Some(x), Some(y)) => x < y,
        _ => match (a.as_str(), b.as_str()) {
            (Some(x), Some(y)) => x < y,
            _ => false,
        },
    }
}

fn stage_sort(pipe: Pipe, by: &str, desc: bool) -> Pipe {
    let mut idx: Vec<usize> = (0..pipe.rec.len()).collect();
    idx.sort_by(|&i, &j| {
        let ka = sort_key(&pipe.rec[i], &pipe.payload[i], by);
        let kb = sort_key(&pipe.rec[j], &pipe.payload[j], by);
        // stable: sort_by is stable; use explicit ordering
        let ord = if desc {
            key_gt(&ka, &kb)
        } else {
            key_lt(&ka, &kb)
        };
        match ord {
            true => std::cmp::Ordering::Less,
            false => {
                let back = if desc { key_lt(&ka, &kb) } else { key_gt(&ka, &kb) };
                match back {
                    true => std::cmp::Ordering::Greater,
                    false => std::cmp::Ordering::Equal,
                }
            }
        }
    });
    let rec = idx.iter().map(|&i| pipe.rec[i].clone()).collect();
    let payload = idx.iter().map(|&i| pipe.payload[i].clone()).collect();
    Pipe { rec, payload }
}

fn run_pipeline(pipe: Pipe, pipeline: &[Stage]) -> Pipe {
    let mut cur = pipe;
    for st in pipeline {
        cur = match st.stage.as_str() {
            "filter" => stage_filter(cur, st),
            "map" => stage_map(cur, st.target.as_deref().unwrap_or("")),
            "group" => stage_group(cur, st.key.as_deref().unwrap_or(""), st.aggs.as_deref().unwrap_or(&[])),
            "sort" => stage_sort(cur, st.by.as_deref().unwrap_or(""), st.dir.as_deref() == Some("desc")),
            _ => cur,
        };
    }
    cur
}

fn evaluate(input: &Input) -> Vec<Value> {
    let payload = input
        .events
        .iter()
        .map(|e| {
            e.as_object()
                .and_then(|o| o.get("payload"))
                .cloned()
                .unwrap_or(Value::Null)
        })
        .collect();
    let pipe = Pipe {
        rec: input.events.clone(),
        payload,
    };
    run_pipeline(pipe, &input.pipeline).rec
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let path = args
        .get(1)
        .cloned()
        .unwrap_or_else(|| "../../cases/EVENT-CASES.json".to_string());
    let text = std::fs::read_to_string(&path).expect("read cases");
    let cases: Vec<Case> = serde_json::from_str(&text).expect("parse cases");
    let mut all = true;
    for c in &cases {
        let out = Value::Array(evaluate(&c.input));
        let ok = out == c.expected;
        all &= ok;
        println!("CASE {} {}", c.id, ok);
    }
    if !all {
        std::process::exit(1);
    }
}
