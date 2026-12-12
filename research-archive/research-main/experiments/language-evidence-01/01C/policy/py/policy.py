#!/usr/bin/env python3
"""01C R2 policy — Python reference implementation.

Contract: every rule evaluated against subject; matched rules sorted by
priority desc, id asc; deny overrides; else allow; else default; flags in
evaluation order; default_applied = no allow/deny matched.
"""

import json
import sys


def scalar_eq(a, b):
    return type(a) is type(b) and a == b


def num_cmp(op, a, b):
    if not (isinstance(a, (int, float)) and isinstance(b, (int, float))
            and not isinstance(a, bool) and not isinstance(b, bool)):
        return False
    return {"gt": a > b, "gte": a >= b, "lt": a < b, "lte": a <= b}[op]


def eval_op(op, v, w):
    if op == "eq":
        return scalar_eq(v, w)
    if op == "ne":
        return not scalar_eq(v, w)
    if op in ("gt", "gte", "lt", "lte"):
        return num_cmp(op, v, w)
    if op == "in":
        return any(scalar_eq(v, x) for x in w)
    if op == "not_in":
        return all(not scalar_eq(v, x) for x in w)
    return False


def cond_match(cond, subj):
    if cond["field"] not in subj:
        return False
    return eval_op(cond["op"], subj[cond["field"]], cond["value"])


def evaluate(inp):
    matched = sorted(
        (r for r in inp["rules"] if cond_match(r["if"], inp["subject"])),
        key=lambda r: (-r["priority"], r["id"]),
    )
    has_deny = any(r["then"] == "deny" for r in matched)
    has_allow = any(r["then"] == "allow" for r in matched)
    decision = "deny" if has_deny else ("allow" if has_allow else inp["default"])
    flags = [r["then"][5:] for r in matched if r["then"].startswith("flag:")]
    return {
        "decision": decision,
        "matched": [r["id"] for r in matched],
        "flags": flags,
        "default_applied": not has_deny and not has_allow,
    }


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "../../cases/POLICY-CASES.json"
    with open(path, encoding="utf-8") as f:
        cases = json.load(f)
    all_ok = True
    for c in cases:
        ok = evaluate(c["input"]) == c["expected"]
        all_ok = all_ok and ok
        print(f"CASE {c['id']} {str(ok).lower()}")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
