#!/usr/bin/env python3
"""05: Primary A2 - mechanism specificity (the key result).

Frozen estimator:
  per-task delta = HIGH churn - LOW churn (task mean, conditional)
  A2 = mean(delta on matched) - mean(delta on neutral)
Test: EXHAUSTIVE task-label permutation over the 24 tasks (assign 12 of 24
as "matched"; C(24,12) = 2,704,156) under the prespecified exchangeability
assumption. NOT randomization inference; inferential scope = specificity
within this task set.

Zero-window rule: non-evaluable tasks (one arm without a churn window) are
reported and excluded from group means inside every permutation; the p-value
is computed over the valid permutations. No imputation, no substitution.
"""

import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    by_id = {r["task_id"]: r for r in rows}
    deltas = []
    evaluable = []
    for t in common.TASKS:
        r = by_id[t]
        if r["evaluable"] == "True":
            deltas.append(float(r["delta_task"]))
            evaluable.append(True)
        else:
            deltas.append(None)
            evaluable.append(False)
    n_tasks = len(common.TASKS)
    non_eval_ids = [t for t, r in zip(common.TASKS, evaluable) if not r]

    matched_idx = set(range(12))          # M01..M12 positions
    neutral_idx = set(range(12, 24))      # N01..N12 positions

    def stat_of(matched_set):
        sel = [deltas[i] for i in matched_set if evaluable[i]]
        comp = [deltas[i] for i in range(n_tasks)
                if i not in matched_set and evaluable[i]]
        if not sel or not comp:
            return None
        return sum(sel) / len(sel) - sum(comp) / len(comp)

    obs = stat_of(matched_idx)
    total_perms = 0
    valid_perms = 0
    count_ge = 0
    count_le = 0
    perm_sum = 0.0
    for comb in itertools.combinations(range(n_tasks), 12):
        total_perms += 1
        s = stat_of(set(comb))
        if s is None:
            continue
        valid_perms += 1
        perm_sum += s
        if abs(s) >= abs(obs):
            count_ge += 1
        if s <= obs:
            count_le += 1

    result = {
        "statistic": obs,
        "estimator": "mean(delta matched) - mean(delta neutral)",
        "prespecified_tasks": n_tasks,
        "evaluable_tasks": sum(evaluable),
        "non_evaluable_task_ids": non_eval_ids,
        "n_permutations_total": total_perms,
        "n_permutations_valid": valid_perms,
        "mean_permutation_statistic": perm_sum / valid_perms,
        "p_two_sided": count_ge / float(valid_perms),
        "directional_proportion_stat_le_obs": count_le / float(valid_perms),
        "test": "exhaustive task-label permutation C(24,12) under "
                "prespecified exchangeability; two-sided; conditioned on the "
                "evaluable subset inside each permutation (zero-window rule)",
        "interpretation_scope": "specificity within this prospectively "
                                "constructed matched/neutral task set, not a "
                                "universal causal interaction",
    }
    common.merge_json(os.path.join(common.ANALYSIS, "PRIMARY-RESULTS.json"),
                      "A2", result)
    print("A2: obs=%.4f p_two=%.6f valid_perms=%d/%d" %
          (obs, result["p_two_sided"], valid_perms, total_perms))
    return 0


if __name__ == "__main__":
    sys.exit(main())
