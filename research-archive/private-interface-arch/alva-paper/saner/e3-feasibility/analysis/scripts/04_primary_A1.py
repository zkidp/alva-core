#!/usr/bin/env python3
"""04: Primary A1 - mechanism presence on matched tasks.

Frozen estimator: MEAN task-level paired HIGH-LOW churn difference on
matched tasks (median = descriptive only). Test: exact sign-flip
permutation over the evaluable matched task pairs (2^k; k=12 -> 4096),
two-sided, as specified in experiment3-preregistration.md v2.4 and
D-ANALYSIS-PLAN.md v1.1.
"""

import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    matched = [r for r in rows if r["group"] == "matched"]
    matched = sorted(matched, key=lambda r: r["task_id"])
    prespecified = len(matched)
    eval_rows = [r for r in matched if r["evaluable"] == "True"]
    deltas = [float(r["delta_task"]) for r in eval_rows]
    non_eval = [r["task_id"] for r in matched if r["evaluable"] == "False"]

    obs_mean = sum(deltas) / len(deltas) if deltas else None
    obs_median = statistics.median(deltas) if deltas else None

    k = len(deltas)
    n_perm = 2 ** k
    count = 0
    if k > 0:
        for mask in range(n_perm):
            s = 0.0
            for i, d in enumerate(deltas):
                s += d if (mask >> i) & 1 else -d
            stat = s / k
            if abs(stat) >= abs(obs_mean):
                count += 1
    p_two = count / float(n_perm) if n_perm else None

    result = {
        "prespecified_matched_tasks": prespecified,
        "evaluable_matched_tasks": k,
        "non_evaluable_task_ids": non_eval,
        "mean_delta": obs_mean,
        "median_delta_descriptive_only": obs_median,
        "n_permutations": n_perm,
        "p_two_sided_sign_flip": p_two,
        "estimator": "MEAN task-level paired HIGH-LOW churn diff",
        "test": "exact sign-flip permutation over evaluable matched pairs, "
                "two-sided",
    }
    common.merge_json(os.path.join(common.ANALYSIS, "PRIMARY-RESULTS.json"),
                      "A1", result)
    print("A1: evaluable=%d/%d mean_delta=%.4f median=%.4f p_two=%.6f" %
          (k, prespecified, obs_mean if obs_mean is not None else float("nan"),
           obs_median if obs_median is not None else float("nan"),
           p_two if p_two is not None else float("nan")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
