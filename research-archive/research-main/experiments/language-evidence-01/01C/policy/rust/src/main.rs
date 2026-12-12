//! 01C R2 policy — Rust reference implementation.
//!
//! Contract: every rule evaluated against subject (eq/ne/gt/gte/lt/lte/in;
//! missing field -> false; no coercion); matched rules sorted by priority
//! desc, id asc; deny overrides; else allow; else default; flags in
//! evaluation order; default_applied = no allow/deny matched.

use serde::Deserialize;
use serde_json::Value;
use std::cmp::Ordering;

#[derive(Deserialize, Clone)]
struct Cond {
    field: String,
    op: String,
    value: Value,
}

#[derive(Deserialize, Clone)]
struct Rule {
    id: String,
    priority: i64,
    #[serde(rename = "if")]
    cond: Cond,
    #[serde(rename = "then")]
    effect: String,
}

#[derive(Deserialize)]
struct Input {
    rules: Vec<Rule>,
    subject: Value,
    #[serde(rename = "default")]
    default: String,
}

#[derive(Deserialize)]
struct Case {
    id: String,
    input: Input,
    expected: Value,
}

#[derive(Debug)]
struct PolicyResult {
    decision: String,
    matched: Vec<String>,
    flags: Vec<String>,
    default_applied: bool,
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
        "not_in" => w
            .as_array()
            .map(|xs| xs.iter().all(|x| !scalar_eq(v, x)))
            .unwrap_or(false),
        _ => false,
    }
}

fn cond_match(cond: &Cond, subj: &Value) -> bool {
    let Some(obj) = subj.as_object() else {
        return false;
    };
    let Some(v) = obj.get(&cond.field) else {
        return false;
    };
    eval_op(&cond.op, v, &cond.value)
}

fn evaluate(input: &Input) -> PolicyResult {
    let mut matched: Vec<&Rule> = input
        .rules
        .iter()
        .filter(|r| cond_match(&r.cond, &input.subject))
        .collect();
    matched.sort_by(|a, b| {
        // priority desc, then id asc
        b.priority
            .cmp(&a.priority)
            .then_with(|| a.id.cmp(&b.id))
    });
    let has_deny = matched.iter().any(|r| r.effect == "deny");
    let has_allow = matched.iter().any(|r| r.effect == "allow");
    let decision = if has_deny {
        "deny".to_string()
    } else if has_allow {
        "allow".to_string()
    } else {
        input.default.clone()
    };
    let flags = matched
        .iter()
        .filter_map(|r| r.effect.strip_prefix("flag:").map(|s| s.to_string()))
        .collect();
    let ids = matched.iter().map(|r| r.id.clone()).collect();
    PolicyResult {
        decision,
        matched: ids,
        flags,
        default_applied: !has_deny && !has_allow,
    }
}

fn result_to_json(r: &PolicyResult) -> Value {
    serde_json::json!({
        "decision": r.decision,
        "matched": r.matched,
        "flags": r.flags,
        "default_applied": r.default_applied,
    })
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let path = args
        .get(1)
        .cloned()
        .unwrap_or_else(|| "../../cases/POLICY-CASES.json".to_string());
    let text = std::fs::read_to_string(&path).expect("read cases");
    let cases: Vec<Case> = serde_json::from_str(&text).expect("parse cases");
    let mut all = true;
    for c in &cases {
        let out = result_to_json(&evaluate(&c.input));
        let ok = out == c.expected;
        all &= ok;
        println!("CASE {} {}", c.id, ok);
    }
    if !all {
        std::process::exit(1);
    }
}
