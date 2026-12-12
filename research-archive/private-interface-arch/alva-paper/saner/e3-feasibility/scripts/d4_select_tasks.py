#!/usr/bin/env python3
"""D4 deterministic final selection (8 matched + 8 neutral from 24).

Frozen rule (D-ANALYSIS-PLAN.md): minimize mean over covariates of
|z_M(c) - z_N(c)| with the full-24-pool standardization; matched diversity
constraints; lexicographic tie-break by candidate ID.
"""

import itertools
import json
import os
import statistics
import sys

CANDIDATES = r"%USERPROFILE%\Desktop\alva-repos\alva-core\tests\e3\candidates"
COVS = ["touched_functions", "modules", "call_depth", "mutations", "loc"]

# C1-frozen static properties (from the qualified pool; outcome-independent).
CALLERS = {"M01": 1, "M02": 2, "M03": 3, "M04": 0, "M05": 1, "M06": 1,
           "M07": 1, "M08": 2, "M09": 1, "M10": 4, "M11": 2, "M12": 1}
PARAM_TYPE = {"M01": "i64", "M02": "string", "M03": "bool", "M04": "i64",
              "M05": "i64", "M06": "string", "M07": "i64", "M08": "bytes",
              "M09": "string", "M10": "i64", "M11": "string", "M12": "i64"}


def load_pool():
    rows = {}
    for cid in sorted(os.listdir(CANDIDATES)):
        if not (cid[0] in "MN" and cid[1:].isdigit()):
            continue
        m = json.load(open(os.path.join(CANDIDATES, cid, "candidate.json"),
                           encoding="utf-8"))
        rows[cid] = (m["group"], m["structural"])
    return rows


def std(xs):
    sd = statistics.pstdev(xs)
    return [(x - statistics.mean(xs)) / sd if sd else 0.0 for x in xs]


def diversity_ok(ms, rows):
    buckets = {0 if CALLERS[m] == 0 else (1 if CALLERS[m] == 1 else
               (2 if CALLERS[m] == 2 else 3)) for m in ms}
    types = {PARAM_TYPE[m] for m in ms}
    nested = any(rows[m][1]["call_depth"] >= 1 for m in ms)
    cross = any(rows[m][1]["modules"] >= 2 for m in ms)
    return (buckets >= {0, 1, 2, 3} and types >= {"i64", "string", "bool",
                                                  "bytes"}
            and nested and cross)


def main():
    rows = load_pool()
    ms = sorted(k for k, v in rows.items() if v[0] == "matched")
    ns = sorted(k for k, v in rows.items() if v[0] == "neutral")
    zmap = {}
    for c in COVS:
        vals = [rows[k][1][c] for k in ms + ns]
        z = std(vals)
        for k in ms + ns:
            zmap.setdefault(k, {})[c] = z[ms.index(k) if k in ms
                                         else len(ms) + ns.index(k)]
    best = None
    for m8 in itertools.combinations(ms, 8):
        if not diversity_ok(m8, rows):
            continue
        for n8 in itertools.combinations(ns, 8):
            score = statistics.mean(
                abs(sum(zmap[m][c] for m in m8) / 8
                    - sum(zmap[n][c] for n in n8) / 8)
                for c in COVS)
            key = tuple(sorted(m8)) + tuple(sorted(n8))
            if best is None or score < best[0] or (
                    score == best[0] and key < best[1]):
                best = (score, key)
    _, key = best
    m8 = [k for k in key if k[0] == "M"]
    n8 = [k for k in key if k[0] == "N"]
    print("SELECTED MATCHED:", ", ".join(m8))
    print("SELECTED NEUTRAL :", ", ".join(n8))
    print("objective (mean |zM-zN| over covariates):",
          round(best[0], 4))
    print()
    print("| covariate | zM | zN | |diff| |")
    for c in COVS:
        zm = sum(zmap[m][c] for m in m8) / 8
        zn = sum(zmap[n][c] for n in n8) / 8
        print(f"| {c} | {zm:+.3f} | {zn:+.3f} | {abs(zm-zn):.3f} |")
    print("tie-break: lexicographic by candidate ID")
    return 0


if __name__ == "__main__":
    sys.exit(main())
