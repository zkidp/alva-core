#!/usr/bin/env python3
"""01C R1 resolver — Python reference implementation.

Contract identical to the frozen Alva implementation: deterministic sorted
traversal; highest satisfying version; dependency closure = union of
dependencies of every satisfying version; missing/conflict/cycle;
topological plan with lexicographic ties; root excluded.
"""

import json
import sys


def cmp_parts(a: str, b: str) -> int:
    pa = [int(x) for x in a.split(".")]
    pb = [int(x) for x in b.split(".")]
    n = max(len(pa), len(pb))
    pa += [0] * (n - len(pa))
    pb += [0] * (n - len(pb))
    return (pa > pb) - (pa < pb)


def cons1_ok(cons: str, ver: str) -> bool:
    if cons == "any":
        return True
    if cons.startswith(">="):
        return cmp_parts(ver, cons[2:]) >= 0
    if cons.startswith("<"):
        return cmp_parts(ver, cons[1:]) < 0
    return cmp_parts(ver, cons) == 0


def cons_ok(cons: str, ver: str) -> bool:
    return all(cons1_ok(c, ver) for c in cons.split(","))


def cons_all(conses, ver: str) -> bool:
    return all(cons_ok(c, ver) for c in conses)


def select_ver(versions, conses):
    best = None
    for i, e in enumerate(versions):
        if cons_all(conses, e["version"]):
            if best is None or cmp_parts(e["version"], versions[best]["version"]) > 0:
                best = i
    return best


def union_deps(versions, conses):
    acc = {}
    for e in versions:
        if cons_all(conses, e["version"]) and "dependencies" in e:
            for k, c in e["dependencies"].items():
                acc[k] = c
    return acc


def chain_suffix(chain, name):
    out = []
    started = False
    for c in chain:
        if c == name:
            out.append(c)
            started = True
        elif started:
            out.append(c)
    return out


def walk(reg, name, cons, chain, st):
    if name in chain:
        return None, {"status": "cycle", "packages": chain_suffix(chain, name)}
    versions = reg.get(name)
    if versions is None:
        return None, {"status": "missing", "package": name}
    was = name in st["order"]
    st["cmap"].setdefault(name, []).append(cons)
    if not was:
        st["order"].append(name)
    conses = st["cmap"][name]
    sel = select_ver(versions, conses)
    if sel is None:
        return None, {"status": "conflict", "package": name, "constraints": conses}
    st["selected"][name] = versions[sel]["version"]
    if not was:
        deps = union_deps(versions, conses)
        st["depmap"][name] = deps
        for k in sorted(deps):
            st, err = walk(reg, k, deps[k], chain + [name], st)
            if err:
                return None, err
    return st, None


def fin_sel(reg, st):
    for name in st["order"]:
        if select_ver(reg[name], st["cmap"][name]) is None:
            return {"status": "conflict", "package": name, "constraints": st["cmap"][name]}
    return None


def emit_plan(st, name, visited, plan):
    if name in visited:
        return
    visited.add(name)
    for d in sorted(st["depmap"].get(name, {})):
        emit_plan(st, d, visited, plan)
    plan.append({"name": name, "version": st["selected"][name]})


def resolve(inp):
    st = {"cmap": {}, "order": [], "selected": {}, "depmap": {}}
    for k in sorted(inp["root"]["dependencies"]):
        st, err = walk(inp["registry"], k, inp["root"]["dependencies"][k], [], st)
        if err:
            return err
    err = fin_sel(inp["registry"], st)
    if err:
        return err
    plan = []
    visited = set()
    for name in st["order"]:
        emit_plan(st, name, visited, plan)
    return {"status": "resolved", "plan": plan}


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "../../cases/RESOLVER-CASES.json"
    with open(path, encoding="utf-8") as f:
        cases = json.load(f)
    all_ok = True
    for c in cases:
        ok = resolve(c["input"]) == c["expected"]
        all_ok = all_ok and ok
        print(f"CASE {c['id']} {str(ok).lower()}")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
