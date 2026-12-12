//! 01C R1 resolver — Rust reference implementation.
//!
//! Algorithmic contract identical to the frozen Alva implementation:
//!   - deterministic traversal (sorted keys everywhere)
//!   - selected version = highest satisfying (numeric dotted compare)
//!   - dependency closure = union of dependencies declared by EVERY
//!     satisfying version (registry-graph reading; required by R01)
//!   - failures: missing / conflict / cycle; plan = topological, ties
//!     lexicographic, root excluded

use serde::Deserialize;
use serde_json::Value;
use std::cmp::Ordering;
use std::collections::BTreeMap;

#[derive(Debug)]
struct WState {
    cmap: BTreeMap<String, Vec<String>>,
    order: Vec<String>,
    selected: BTreeMap<String, String>,
    depmap: BTreeMap<String, BTreeMap<String, String>>,
}

impl WState {
    fn new() -> Self {
        WState {
            cmap: BTreeMap::new(),
            order: Vec::new(),
            selected: BTreeMap::new(),
            depmap: BTreeMap::new(),
        }
    }
}

#[derive(Debug)]
enum ResolveResult {
    Resolved(Vec<(String, String)>),
    Conflict { package: String, constraints: Vec<String> },
    Missing { package: String },
    Cycle { packages: Vec<String> },
    #[allow(dead_code)] // spec-defined output shape; not produced by these cases
    Error { message: String },
}

#[derive(Deserialize)]
struct Input {
    root: Root,
    registry: BTreeMap<String, Vec<Entry>>,
}

#[derive(Deserialize)]
struct Root {
    #[allow(dead_code)]
    name: String,
    dependencies: BTreeMap<String, String>,
}

#[derive(Deserialize)]
struct Entry {
    version: String,
    #[serde(default)]
    dependencies: BTreeMap<String, String>,
}

#[derive(Deserialize)]
struct Case {
    id: String,
    input: Input,
    expected: Value,
}

fn cmp_parts(a: &str, b: &str) -> Ordering {
    let pa: Vec<i64> = a.split('.').map(|x| x.parse().unwrap_or(0)).collect();
    let pb: Vec<i64> = b.split('.').map(|x| x.parse().unwrap_or(0)).collect();
    let n = pa.len().max(pb.len());
    for i in 0..n {
        let x = pa.get(i).copied().unwrap_or(0);
        let y = pb.get(i).copied().unwrap_or(0);
        match x.cmp(&y) {
            Ordering::Equal => continue,
            other => return other,
        }
    }
    Ordering::Equal
}

fn cons1_ok(cons: &str, ver: &str) -> bool {
    if cons == "any" {
        return true;
    }
    if let Some(r) = cons.strip_prefix(">=") {
        return cmp_parts(ver, r) != Ordering::Less;
    }
    if let Some(r) = cons.strip_prefix('<') {
        return cmp_parts(ver, r) == Ordering::Less;
    }
    cmp_parts(ver, cons) == Ordering::Equal
}

fn cons_ok(cons: &str, ver: &str) -> bool {
    cons.split(',').all(|c| cons1_ok(c, ver))
}

fn cons_all(conses: &[String], ver: &str) -> bool {
    conses.iter().all(|c| cons_ok(c, ver))
}

/// Highest satisfying index, or None.
fn select_ver(versions: &[Entry], conses: &[String]) -> Option<usize> {
    let mut best: Option<usize> = None;
    for (i, e) in versions.iter().enumerate() {
        if cons_all(conses, &e.version) {
            match best {
                None => best = Some(i),
                Some(b) if cmp_parts(&e.version, &versions[b].version) == Ordering::Greater => {
                    best = Some(i)
                }
                _ => {}
            }
        }
    }
    best
}

/// Union of dependencies declared by every satisfying version.
fn union_deps(versions: &[Entry], conses: &[String]) -> BTreeMap<String, String> {
    let mut acc = BTreeMap::new();
    for e in versions {
        if cons_all(conses, &e.version) {
            for (k, c) in &e.dependencies {
                acc.insert(k.clone(), c.clone());
            }
        }
    }
    acc
}

fn chain_suffix(chain: &[String], name: &str) -> Vec<String> {
    let mut r = Vec::new();
    let mut started = false;
    for c in chain {
        if c == name {
            r.push(c.clone());
            started = true;
        } else if started {
            r.push(c.clone());
        }
    }
    r
}

fn walk(
    reg: &BTreeMap<String, Vec<Entry>>,
    name: &str,
    cons: &str,
    chain: &[String],
    st: WState,
) -> Result<WState, ResolveResult> {
    if chain.iter().any(|c| c == name) {
        return Err(ResolveResult::Cycle {
            packages: chain_suffix(chain, name),
        });
    }
    let versions = match reg.get(name) {
        Some(v) => v,
        None => {
            return Err(ResolveResult::Missing {
                package: name.to_string(),
            })
        }
    };
    let mut st = st;
    let was = st.cmap.contains_key(name);
    st.cmap.entry(name.to_string()).or_default().push(cons.to_string());
    if !st.order.iter().any(|o| o == name) {
        st.order.push(name.to_string());
    }
    let conses = st.cmap.get(name).unwrap();
    let sel = match select_ver(versions, conses) {
        Some(i) => i,
        None => {
            return Err(ResolveResult::Conflict {
                package: name.to_string(),
                constraints: conses.clone(),
            })
        }
    };
    let ver = versions[sel].version.clone();
    let deps = union_deps(versions, conses);
    st.selected.insert(name.to_string(), ver);
    if !was {
        st.depmap.insert(name.to_string(), deps.clone());
        let mut chain2 = chain.to_vec();
        chain2.push(name.to_string());
        for k in deps.keys() {
            st = walk(reg, k, &deps[k], &chain2, st)?;
        }
    }
    Ok(st)
}

fn fin_sel(reg: &BTreeMap<String, Vec<Entry>>, st: &WState) -> Result<(), ResolveResult> {
    for name in &st.order {
        let versions = &reg[name];
        let conses = st.cmap.get(name).unwrap();
        if select_ver(versions, conses).is_none() {
            return Err(ResolveResult::Conflict {
                package: name.clone(),
                constraints: conses.clone(),
            });
        }
    }
    Ok(())
}

fn emit_plan(
    st: &WState,
    name: &str,
    visited: &mut BTreeMap<String, ()>,
    plan: &mut Vec<(String, String)>,
) {
    if visited.contains_key(name) {
        return;
    }
    visited.insert(name.to_string(), ());
    if let Some(deps) = st.depmap.get(name) {
        for d in deps.keys() {
            emit_plan(st, d, visited, plan);
        }
    }
    plan.push((name.to_string(), st.selected[name].clone()));
}

fn resolve(input: &Input) -> ResolveResult {
    let mut st = WState::new();
    let deps = &input.root.dependencies;
    for k in deps.keys() {
        st = match walk(&input.registry, k, &deps[k], &[], st) {
            Ok(s) => s,
            Err(e) => return e,
        };
    }
    if let Err(e) = fin_sel(&input.registry, &st) {
        return e;
    }
    let mut plan = Vec::new();
    let mut visited = BTreeMap::new();
    for name in &st.order {
        emit_plan(&st, name, &mut visited, &mut plan);
    }
    ResolveResult::Resolved(plan)
}

fn result_to_json(r: &ResolveResult) -> Value {
    match r {
        ResolveResult::Resolved(plan) => {
            let arr: Vec<Value> = plan
                .iter()
                .map(|(n, v)| {
                    serde_json::json!({ "name": n, "version": v })
                })
                .collect();
            serde_json::json!({ "status": "resolved", "plan": arr })
        }
        ResolveResult::Conflict { package, constraints } => {
            serde_json::json!({ "status": "conflict", "package": package, "constraints": constraints })
        }
        ResolveResult::Missing { package } => {
            serde_json::json!({ "status": "missing", "package": package })
        }
        ResolveResult::Cycle { packages } => {
            serde_json::json!({ "status": "cycle", "packages": packages })
        }
        ResolveResult::Error { message } => {
            serde_json::json!({ "status": "error", "message": message })
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let path = args
        .get(1)
        .cloned()
        .unwrap_or_else(|| "../../cases/RESOLVER-CASES.json".to_string());
    let text = std::fs::read_to_string(&path).expect("read cases");
    let cases: Vec<Case> = serde_json::from_str(&text).expect("parse cases");
    let mut all = true;
    for c in &cases {
        let out = result_to_json(&resolve(&c.input));
        let ok = out == c.expected;
        all &= ok;
        println!("CASE {} {}", c.id, ok);
    }
    if !all {
        std::process::exit(1);
    }
}
