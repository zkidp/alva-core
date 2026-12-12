#!/usr/bin/env python3
"""01C R3 event pipeline — Python reference implementation.

Contract: stages left to right; filter (top-level then payload field
resolution, missing -> false); map {target: payload[target]}; group by
payload key, first-appearance order, aggs count/sum/min/max; stable sort by
top-level-then-payload key asc/desc.
"""

import json
import sys
from functools import cmp_to_key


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
    return False


def field_lookup(ev, pl, field):
    return ev[field] if field in ev else pl.get(field, None)


def cond_match(stage, ev, pl):
    if stage["field"] not in ev and stage["field"] not in pl:
        return False
    return eval_op(stage["op"], field_lookup(ev, pl, stage["field"]), stage["value"])


def num_or_zero(pl, field):
    v = pl.get(field)
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def stage_filter(recs, pops, stage):
    nr, np = [], []
    for r, p in zip(recs, pops):
        if cond_match(stage, r, p):
            nr.append(r)
            np.append(p)
    return nr, np


def stage_map(recs, pops, stage):
    t = stage["target"]
    return [{t: p.get(t)} for p in pops], pops


def stage_group(recs, pops, stage):
    key, aggs = stage["key"], stage["aggs"]
    groups = []
    for p in pops:
        kv = p.get(key)
        g = next((g for g in groups if g["key"] == kv), None)
        if g is None:
            g = {"key": kv, "count": 0, "sum": 0, "min": None, "max": None}
            groups.append(g)
        for a in aggs:
            op = a["op"]
            if op == "count":
                g["count"] += 1
            elif op == "sum":
                g["sum"] += num_or_zero(p, a.get("field"))
            elif op == "min":
                v = p.get(a.get("field"))
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if g["min"] is None or v < g["min"]:
                        g["min"] = v
            elif op == "max":
                v = p.get(a.get("field"))
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if g["max"] is None or v > g["max"]:
                        g["max"] = v
    out = []
    for g in groups:
        rec = {"key": g["key"]}
        for a in aggs:
            op = a["op"]
            rec[op] = g["count"] if op == "count" else (
                g["sum"] if op == "sum" else (g["min"] if op == "min" else g["max"]))
        out.append(rec)
    return out, out


def key_gt(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a > b
    if isinstance(a, str) and isinstance(b, str):
        return a > b
    return False


def key_lt(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a < b
    if isinstance(a, str) and isinstance(b, str):
        return a < b
    return False


def stage_sort(recs, pops, stage):
    by, desc = stage["by"], stage["dir"] == "desc"

    def cmp(i, j):
        ka = field_lookup(recs[i], pops[i], by)
        kb = field_lookup(recs[j], pops[j], by)
        if desc:
            return -1 if key_gt(ka, kb) else (1 if key_lt(ka, kb) else 0)
        return -1 if key_lt(ka, kb) else (1 if key_gt(ka, kb) else 0)

    order = sorted(range(len(recs)), key=cmp_to_key(cmp))
    return [recs[i] for i in order], [pops[i] for i in order]


def run_pipeline(recs, pops, pipeline):
    for s in pipeline:
        kind = s["stage"]
        if kind == "filter":
            recs, pops = stage_filter(recs, pops, s)
        elif kind == "map":
            recs, pops = stage_map(recs, pops, s)
        elif kind == "group":
            recs, pops = stage_group(recs, pops, s)
        elif kind == "sort":
            recs, pops = stage_sort(recs, pops, s)
    return recs


def evaluate(inp):
    events = inp["events"]
    pops = [e["payload"] for e in events]
    return run_pipeline(list(events), pops, inp["pipeline"])


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "../../cases/EVENT-CASES.json"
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
