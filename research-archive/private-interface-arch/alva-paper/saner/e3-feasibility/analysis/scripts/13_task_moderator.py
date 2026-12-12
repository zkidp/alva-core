#!/usr/bin/env python3
"""13: blinded task-level moderator (exploratory).

Static covariates are extracted ONLY from the C1-frozen candidate.json
files (recorded in C1-FREEZE-MANIFEST.md), i.e. they were fixed before any
model outcome existed. The coordination-burden hypothesis:

  interface benefit (delta = HIGH - LOW churn) depends on task structure
  (migration fan-out / touched functions / expected mutations / LOC).

Reported as Spearman rank correlations + a scatter for fan-out. Purely
exploratory; no inferential claim.
"""

import argparse
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


COVS = ["touched_functions", "modules", "call_depth", "mutations", "loc"]


def extract_candidates(candidates_dir):
    out = {}
    for t in common.TASKS:
        p = os.path.join(candidates_dir, t, "candidate.json")
        with open(p, encoding="utf-8") as fh:
            c = json.load(fh)
        struct = c.get("structural", {})
        verifier = c.get("verifier", {})
        fan_out = sum(
            1 for s in verifier.get("structural", [])
            if s.get("kind") == "call_arg_count")
        out[t] = {
            "group": c.get("group"),
            "fan_out_callers": fan_out,
            "structural": struct,
            "candidate_hash": None,  # filled from C1 manifest if available
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    default_cand = os.path.normpath(os.path.join(
        common.FEAS, "..", "..", "..", "..", "alva-core",
        "tests", "e3", "candidates"))
    ap.add_argument("--candidates-dir", default=default_cand)
    args = ap.parse_args()
    candidates_dir = os.path.normpath(args.candidates_dir)
    if not os.path.isdir(candidates_dir):
        sys.exit("candidates dir not found: %s" % candidates_dir)

    cand = extract_candidates(candidates_dir)
    task_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                  "TASK-LEVEL.csv"))
    by_id = {r["task_id"]: r for r in task_rows}

    records = []
    for t in common.TASKS:
        r = by_id[t]
        if r["evaluable"] != "True":
            continue
        c = cand[t]
        records.append({
            "task_id": t,
            "group": c["group"],
            "delta_task": float(r["delta_task"]),
            "fan_out_callers": c["fan_out_callers"],
            "touched_functions": c["structural"].get("touched_functions"),
            "modules": c["structural"].get("modules"),
            "call_depth": c["structural"].get("call_depth"),
            "mutations": c["structural"].get("mutations"),
            "loc": c["structural"].get("loc"),
        })

    def corr(rows, cov):
        x = [r[cov] for r in rows if r[cov] is not None]
        y = [r["delta_task"] for r in rows if r[cov] is not None]
        if len(x) < 3 or len(set(x)) < 2:
            return None
        rho, p = spearmanr(x, y)
        return {"n": len(x), "spearman_rho": float(rho), "p": float(p)}

    result = {
        "covariates": COVS + ["fan_out_callers"],
        "all_evaluable": {c: corr(records, c) for c in
                          COVS + ["fan_out_callers"]},
        "matched_only": {c: corr([r for r in records
                                  if r["group"] == "matched"], c) for c in
                         COVS + ["fan_out_callers"]},
        "neutral_only": {c: corr([r for r in records
                                  if r["group"] == "neutral"], c) for c in
                         COVS + ["fan_out_callers"]},
        "records": records,
        "label": "exploratory; covariates frozen in C1 before outcomes; "
                 "Spearman rank correlations only",
    }
    path = os.path.join(common.ANALYSIS, "MODERATOR-RESULTS.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("Moderator written:", path)
    print("  fan_out rho: all=%.3f matched=%.3f neutral=%.3f" % (
        (result["all_evaluable"]["fan_out_callers"] or {}).get(
            "spearman_rho", float("nan")),
        (result["matched_only"]["fan_out_callers"] or {}).get(
            "spearman_rho", float("nan")),
        (result["neutral_only"]["fan_out_callers"] or {}).get(
            "spearman_rho", float("nan"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
