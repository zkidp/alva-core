#!/usr/bin/env python3
"""02: build RUN-LEVEL.csv (one row per formal run, 96 rows)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

FIELDNAMES = [
    "task_id", "group", "arm", "rep",
    "window_reached", "churn",
    "churn_DISCOVERY", "churn_FAILED", "churn_ABORT", "churn_CHECK_FAIL",
    "churn_SUPERSEDED",
    "total_tool_calls", "mutation_calls", "failed_calls", "check_fail_count",
    "abort_count", "operations_to_first_commit",
    "verifier_ok", "termination",
    "wall_seconds",
    "api_turns",
    "prompt_tokens", "cache_hit_tokens", "cache_miss_tokens",
    "completion_tokens", "reasoning_tokens",
    "run_dir",
]


def main():
    rows = []
    for t in common.TASKS:
        for a in common.ARMS:
            for r in common.REPS:
                run = common.load_run(t, a, r)
                p, traj, ver, fs, churn, tel = (
                    run["prov"], run["traj"], run["ver"], run["fs"],
                    run["churn"], run["tel"])
                brk = churn.get("breakdown", {})
                mut_cls = set(common.CLASSIFIER.FROZEN_CLASSES)
                is_mut = lambda tool: (common.CLASSIFIER.FROZEN_CLASSES.get(
                    tool) == "MUTATION")
                first_commit = next(
                    (i + 1 for i, c in enumerate(traj)
                     if c.get("tool") == "commit_transaction" and c.get("ok")),
                    None)
                wall = (common.parse_iso(p["ended_utc"]) -
                        common.parse_iso(p["started_utc"])).total_seconds()
                rows.append({
                    "task_id": t,
                    "group": "matched" if t.startswith("M") else "neutral",
                    "arm": a,
                    "rep": r,
                    "window_reached": bool(churn.get("window_reached")),
                    "churn": churn.get("primary", 0) if
                    churn.get("window_reached") else "",
                    "churn_DISCOVERY": brk.get("DISCOVERY", 0),
                    "churn_FAILED": brk.get("FAILED", 0),
                    "churn_ABORT": brk.get("ABORT", 0),
                    "churn_CHECK_FAIL": brk.get("CHECK_FAIL", 0),
                    "churn_SUPERSEDED": brk.get("SUPERSEDED", 0),
                    "total_tool_calls": len(traj),
                    "mutation_calls": sum(1 for c in traj
                                          if is_mut(c.get("tool"))),
                    "failed_calls": sum(1 for c in traj if not c.get("ok")),
                    "check_fail_count": sum(
                        1 for c in traj
                        if c.get("tool") == "check_transaction" and
                        not c.get("ok")),
                    "abort_count": sum(
                        1 for c in traj
                        if c.get("tool") == "abort_transaction"),
                    "operations_to_first_commit":
                        first_commit if first_commit else "",
                    "verifier_ok": bool(ver.get("ok")),
                    "termination": p.get("termination"),
                    "wall_seconds": round(wall, 3),
                    "api_turns": len(tel),
                    "prompt_tokens": sum(
                        (x.get("usage") or {}).get("prompt_tokens") or 0
                        for x in tel),
                    "cache_hit_tokens": sum(
                        (x.get("usage") or {}).get(
                            "prompt_cache_hit_tokens") or 0 for x in tel),
                    "cache_miss_tokens": sum(
                        (x.get("usage") or {}).get(
                            "prompt_cache_miss_tokens") or 0 for x in tel),
                    "completion_tokens": sum(
                        (x.get("usage") or {}).get("completion_tokens") or 0
                        for x in tel),
                    "reasoning_tokens": sum(
                        (x.get("usage") or {}).get("reasoning_tokens") or 0
                        for x in tel),
                    "run_dir": run["dir"],
                })
    out = os.path.join(common.ANALYSIS, "RUN-LEVEL.csv")
    common.write_csv(out, FIELDNAMES, rows)
    print("wrote", out, "rows:", len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
