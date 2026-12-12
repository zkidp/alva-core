#!/usr/bin/env python3
"""06: Guardrail B - reachability of the churn window.

Task-level (primary for B): reach_rate per task-arm in {0, 0.5, 1};
B_delta(task) = reach_rate_HIGH - reach_rate_LOW; report mean/median
task-level B_delta with a paired task-level interval (bootstrap) and test
(exact two-sided sign test).

Run-level (descriptive only, runs are nested in tasks and NOT iid
Bernoulli): P(window reached | arm, group) with exact Clopper-Pearson 95%
intervals.
"""

import os
import statistics
import sys

import numpy as np
from scipy.stats import binom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    task_b = []
    for r in rows:
        hi = float(r["HIGH_reach_rate"])
        lo = float(r["LOW_reach_rate"])
        task_b.append(hi - lo)
    mean_b = sum(task_b) / len(task_b)
    median_b = statistics.median(task_b)
    n_plus = sum(1 for x in task_b if x > 0)
    n_minus = sum(1 for x in task_b if x < 0)
    n_nonzero = n_plus + n_minus
    m = min(n_plus, n_minus)
    p_sign = (2.0 * binom.cdf(m, n_nonzero, 0.5)) if n_nonzero else None
    rng = np.random.default_rng(20260827)
    arr = np.asarray(task_b, dtype=float)
    boot = np.array([
        rng.choice(arr, size=len(arr), replace=True).mean()
        for _ in range(9999)])
    ci = (float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))

    # run-level, descriptive only: P(window | arm, group), Clopper-Pearson
    run_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                 "RUN-LEVEL.csv"))
    cells = {}
    for rr in run_rows:
        key = (rr["arm"], rr["group"])
        cells.setdefault(key, []).append(rr["window_reached"] == "True")
    run_level = {}
    for (arm, group), wins in sorted(cells.items()):
        x = sum(1 for w in wins if w)
        n = len(wins)
        lo, hi = common.cp_interval(x, n)
        run_level["%s_%s" % (arm, group)] = {
            "n_runs": n, "n_window_reached": x,
            "p_window_reached": x / float(n),
            "clopper_pearson_95": [lo, hi],
            "descriptive_only": True,
        }

    result = {
        "task_level": {
            "n_tasks": len(task_b),
            "mean_B_delta": mean_b,
            "median_B_delta": median_b,
            "n_positive": n_plus,
            "n_negative": n_minus,
            "n_zero": len(task_b) - n_nonzero,
            "sign_test_p_two_sided": p_sign,
            "bootstrap_95_ci_mean": list(ci),
            "bootstrap_seed": 20260827,
            "n_bootstrap": 9999,
        },
        "run_level_descriptive": run_level,
        "note": "task-level paired is the primary level for B; run-level "
                "Clopper-Pearson is descriptive only because runs are nested "
                "in tasks and not iid Bernoulli",
    }
    common.merge_json(os.path.join(common.ANALYSIS, "PRIMARY-RESULTS.json"),
                      "B", result)
    print("B: mean=%.4f median=%.4f sign_p=%.6f ci=%s" %
          (mean_b, median_b, p_sign if p_sign is not None else float("nan"),
           ci))
    for k, v in run_level.items():
        print("  %s: p=%.3f CP95=[%.3f,%.3f]" %
              (k, v["p_window_reached"], v["clopper_pearson_95"][0],
               v["clopper_pearson_95"][1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
