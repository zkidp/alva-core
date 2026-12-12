#!/usr/bin/env python3
"""10: two-part reachability / churn model (exploratory robustness).

Part 1 (reach): P(run reaches the churn window) per arm x group,
beta-binomial posterior (Beta(1,1) prior). Handles N03/N07/N11 without
imputing a churn score: zero-window runs enter through the reach part only.

Part 2 (churn | reach): conditional churn per arm x group at task level
(frozen conditional estimand), with bootstrap 95% CIs.

Composite (descriptive): E[churn] = P(reach) * E[churn | reach].

Label: exploratory; the frozen primary tests remain A1/A2/B.
"""

import json
import os
import sys

import numpy as np
from scipy.stats import beta as beta_dist

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

SEED = 20260828
N_BOOT = 9999
N_DRAW = 200000


def hdi(samples, mass=0.95):
    s = np.sort(samples)
    n = len(s)
    width = int(np.floor(mass * n))
    if width < 1:
        return (float(s[0]), float(s[-1]))
    diffs = s[width:] - s[: n - width]
    idx = int(np.argmin(diffs))
    return (float(s[idx]), float(s[idx + width]))


def main():
    run_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                 "RUN-LEVEL.csv"))
    task_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                  "TASK-LEVEL.csv"))
    rng = np.random.default_rng(SEED)

    reach = {}
    churn = {}
    composite = {}
    reach_gt = {}
    for group in ("matched", "neutral"):
        for arm in ("LOW", "HIGH"):
            cell = [r for r in run_rows
                    if r["group"] == group and r["arm"] == arm]
            x = sum(1 for r in cell if r["window_reached"] == "True")
            n = len(cell)
            # posterior Beta(1+x, 1+n-x)
            a, b = 1 + x, 1 + n - x
            post = rng.beta(a, b, N_DRAW)
            reach["%s_%s" % (group, arm)] = {
                "x": x, "n": n,
                "posterior_mean": float(a / (a + b)),
                "hdi_95": list(hdi(post)),
            }
            tasks = [r["task_id"] for r in task_rows
                     if r["group"] == group]
            task_means = []
            for t in tasks:
                tr = [r for r in run_rows
                      if r["task_id"] == t and r["arm"] == arm and
                      r["window_reached"] == "True"]
                if tr:
                    task_means.append(float(
                        sum(float(r["churn"]) for r in tr) / len(tr)))
            boot = []
            arr = np.asarray(task_means, dtype=float)
            for _ in range(N_BOOT):
                boot.append(rng.choice(arr, size=len(arr),
                                       replace=True).mean())
            boot = np.asarray(boot)
            cond_mean = float(np.mean(arr))
            churn["%s_%s" % (group, arm)] = {
                "n_tasks_contributing": len(arr),
                "mean": cond_mean,
                "bootstrap_95_ci": list(hdi(boot)),
            }
            composite["%s_%s" % (group, arm)] = {
                "expected_churn": float(a / (a + b)) * cond_mean,
            }
        lo_reach = rng.beta(1 + sum(1 for r in run_rows
                                    if r["group"] == group and
                                    r["arm"] == "LOW" and
                                    r["window_reached"] == "True"),
                            1 + sum(1 for r in run_rows
                                    if r["group"] == group and
                                    r["arm"] == "LOW"), N_DRAW)
        hi_reach = rng.beta(1 + sum(1 for r in run_rows
                                    if r["group"] == group and
                                    r["arm"] == "HIGH" and
                                    r["window_reached"] == "True"),
                            1 + sum(1 for r in run_rows
                                    if r["group"] == group and
                                    r["arm"] == "HIGH"), N_DRAW)
        reach_gt[group] = float(np.mean(hi_reach > lo_reach))

    result = {
        "part1_reach_beta_binomial": reach,
        "part2_churn_conditional_task_level": churn,
        "composite_expected_churn": composite,
        "prob_high_reach_gt_low_reach": reach_gt,
        "seed": SEED,
        "label": "exploratory robustness; zero-window tasks enter via the "
                 "reach part only; primary tests remain frozen A1/A2/B",
    }
    path = os.path.join(common.ANALYSIS, "TWOPART-RESULTS.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("Two-part model written:", path)
    for group in ("matched", "neutral"):
        rl = reach["%s_LOW" % group]
        rh = reach["%s_HIGH" % group]
        print("  %s reach: LOW %.3f [%.3f,%.3f]  HIGH %.3f [%.3f,%.3f]  "
              "P(HIGH>LOW)=%.3f" %
              (group, rl["posterior_mean"], rl["hdi_95"][0],
               rl["hdi_95"][1], rh["posterior_mean"], rh["hdi_95"][0],
               rh["hdi_95"][1], reach_gt[group]))
        cl = churn["%s_LOW" % group]
        ch = churn["%s_HIGH" % group]
        print("  %s churn|reach: LOW %.2f  HIGH %.2f" %
              (group, cl["mean"], ch["mean"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
