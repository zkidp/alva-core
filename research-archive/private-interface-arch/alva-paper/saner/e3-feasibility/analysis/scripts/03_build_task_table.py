#!/usr/bin/env python3
"""03: build TASK-LEVEL.csv (one row per task, 24 rows).

Analysis unit = task. Repetitions are aggregated within task x arm:
  reach_rate = fraction of runs reaching the churn window
  churn_mean = mean churn over window-reaching runs only (conditional)
  delta_task = HIGH_churn_mean - LOW_churn_mean
               (defined ONLY when both arms have >= 1 window-reaching run)
No imputation, no replacement, no post-hoc substitution (frozen rule).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

FIELDNAMES = [
    "task_id", "group",
    "LOW_reach_rate", "HIGH_reach_rate",
    "LOW_churn_mean", "HIGH_churn_mean",
    "delta_task", "evaluable",
    "LOW_runs_window", "HIGH_runs_window",
]


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "RUN-LEVEL.csv"))
    by_task = {}
    for r in rows:
        by_task.setdefault(r["task_id"], []).append(r)
    out_rows = []
    for t in common.TASKS:
        runs = by_task.get(t, [])
        group = "matched" if t.startswith("M") else "neutral"
        arm_vals = {}
        for a in common.ARMS:
            arm_runs = [r for r in runs if r["arm"] == a]
            win = [r for r in arm_runs
                   if r["window_reached"] == "True"]
            reach = len(win) / float(len(arm_runs)) if arm_runs else float("nan")
            churn_vals = [float(r["churn"]) for r in win
                          if r.get("churn") not in (None, "")]
            mean_churn = (sum(churn_vals) / len(churn_vals)
                          if churn_vals else None)
            arm_vals[a] = {"reach": reach, "mean": mean_churn,
                           "n_win": len(win)}
        lo, hi = arm_vals["LOW"], arm_vals["HIGH"]
        evaluable = (lo["mean"] is not None and hi["mean"] is not None)
        delta = hi["mean"] - lo["mean"] if evaluable else None
        out_rows.append({
            "task_id": t,
            "group": group,
            "LOW_reach_rate": "%.2f" % lo["reach"],
            "HIGH_reach_rate": "%.2f" % hi["reach"],
            "LOW_churn_mean": ("%.6f" % lo["mean"]) if lo["mean"] is not None
            else "",
            "HIGH_churn_mean": ("%.6f" % hi["mean"])
            if hi["mean"] is not None else "",
            "delta_task": ("%.6f" % delta) if delta is not None else "",
            "evaluable": "True" if evaluable else "False",
            "LOW_runs_window": lo["n_win"],
            "HIGH_runs_window": hi["n_win"],
        })
    out = os.path.join(common.ANALYSIS, "TASK-LEVEL.csv")
    common.write_csv(out, FIELDNAMES, out_rows)
    print("wrote", out, "rows:", len(out_rows))
    non_eval = [r["task_id"] for r in out_rows if r["evaluable"] == "False"]
    print("non-evaluable tasks:", non_eval if non_eval else "NONE (all 24)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
