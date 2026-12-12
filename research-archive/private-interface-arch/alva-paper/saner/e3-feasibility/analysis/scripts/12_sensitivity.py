#!/usr/bin/env python3
"""12: complete-case sensitivity (exploratory; primary stays frozen).

S1 (frozen primary): evaluable = both arms have >= 1 window-reaching run.
S2 (strict complete-case, descriptive): tasks with 2/2 window-reaching runs
   in BOTH arms.
S3 (exploratory bounds, descriptive): the 3 non-evaluable neutral tasks
   (N03/N07/N11) are assigned delta = min / max observed neutral delta to
   bound the A2 statistic. No imputation is used for any primary claim; the
   frozen zero-window rule is untouched.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    by_id = {r["task_id"]: r for r in rows}

    matched_ids = [t for t in common.TASKS if t.startswith("M")]
    neutral_ids = [t for t in common.TASKS if t.startswith("N")]

    # S1 reference (from PRIMARY-RESULTS)
    primary = common.read_json(os.path.join(common.ANALYSIS,
                                            "PRIMARY-RESULTS.json"))

    # S2 strict complete-case
    def task_eval_strict(t):
        r = by_id[t]
        return (int(r["LOW_runs_window"]) == 2 and
                int(r["HIGH_runs_window"]) == 2)

    m_strict = [float(by_id[t]["delta_task"]) for t in matched_ids
                if task_eval_strict(t)]
    n_strict = [float(by_id[t]["delta_task"]) for t in neutral_ids
                if task_eval_strict(t)]
    s2 = {
        "matched_tasks": [t for t in matched_ids if task_eval_strict(t)],
        "neutral_tasks": [t for t in neutral_ids if task_eval_strict(t)],
        "A1_mean_delta": sum(m_strict) / len(m_strict) if m_strict else None,
        "A2_statistic": (sum(m_strict) / len(m_strict) -
                         sum(n_strict) / len(n_strict))
        if m_strict and n_strict else None,
        "label": "strict complete-case (2/2 windows both arms), descriptive",
    }

    # S3 bounds for the non-evaluable neutral tasks
    eval_neutral_deltas = [float(by_id[t]["delta_task"]) for t in neutral_ids
                           if by_id[t]["evaluable"] == "True"]
    m_deltas = [float(by_id[t]["delta_task"]) for t in matched_ids]
    mean_m = sum(m_deltas) / len(m_deltas)
    non_eval = [t for t in neutral_ids if by_id[t]["evaluable"] == "False"]
    lo, hi = min(eval_neutral_deltas), max(eval_neutral_deltas)
    s3 = {
        "non_evaluable_neutral": non_eval,
        "bound_min_delta": lo,
        "bound_max_delta": hi,
        "A2_statistic_if_neutral_min": mean_m - (
            (sum(eval_neutral_deltas) + lo * len(non_eval)) /
            (len(eval_neutral_deltas) + len(non_eval))),
        "A2_statistic_if_neutral_max": mean_m - (
            (sum(eval_neutral_deltas) + hi * len(non_eval)) /
            (len(eval_neutral_deltas) + len(non_eval))),
        "label": "exploratory bounds; no imputation used for any primary "
                 "claim",
    }

    result = {
        "S1_frozen_primary_reference": {
            "A1_mean_delta": primary["A1"]["mean_delta"],
            "A1_p": primary["A1"]["p_two_sided_sign_flip"],
            "A2_statistic": primary["A2"]["statistic"],
            "A2_p": primary["A2"]["p_two_sided"],
            "non_evaluable": primary["A2"]["non_evaluable_task_ids"],
        },
        "S2_strict_complete_case": s2,
        "S3_neutral_bounds": s3,
    }
    path = os.path.join(common.ANALYSIS, "SENSITIVITY-RESULTS.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("Sensitivity written:", path)
    print("  S2 A1 mean = %s (n=%d); A2 = %s" %
          (s2["A1_mean_delta"], len(s2["matched_tasks"]),
           s2["A2_statistic"]))
    print("  S3 A2 bounds: [%.3f, %.3f]" %
          (s3["A2_statistic_if_neutral_min"],
           s3["A2_statistic_if_neutral_max"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
