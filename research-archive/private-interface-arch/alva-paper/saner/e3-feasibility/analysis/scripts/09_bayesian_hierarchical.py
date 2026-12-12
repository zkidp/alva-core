#!/usr/bin/env python3
"""09: Bayesian hierarchical analysis of task-level deltas.

Purpose (post-hoc, exploratory but pre-specified in this script): turn the
point estimate + permutation p into effect magnitude, uncertainty and
between-task heterogeneity.

Model:
  delta_i ~ N(mu_group[i], tau^2)        i = evaluable tasks
  mu_matched, mu_neutral ~ N(0, 100)
  tau ~ HalfCauchy(0, 5)                 between-task heterogeneity

delta_i is the task-level paired HIGH-LOW conditional churn difference
(frozen zero-window rule: only evaluable tasks enter). The between-task
spread tau includes the small within-task sampling variance of the
2-rep means, so it is conservative for heterogeneity claims.

Sampler: random-walk Metropolis on (mu_matched, mu_neutral, log tau);
fixed seed; weakly informative priors; 120k draws, 20k burn-in, thin 10.
"""

import json
import os
import statistics
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

SEED = 20260828
N_ITER = 120000
BURN = 20000
THIN = 10


def hdi(samples, mass=0.95):
    """Highest-density interval via sorted samples."""
    s = np.sort(samples)
    n = len(s)
    width = int(np.floor(mass * n))
    if width < 1:
        return (float(s[0]), float(s[-1]))
    diffs = s[width:] - s[: n - width]
    idx = int(np.argmin(diffs))
    return (float(s[idx]), float(s[idx + width]))


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    matched = [float(r["delta_task"]) for r in rows
               if r["group"] == "matched" and r["evaluable"] == "True"]
    neutral = [float(r["delta_task"]) for r in rows
               if r["group"] == "neutral" and r["evaluable"] == "True"]
    deltas = np.array(matched + neutral, dtype=float)
    groups = np.array([0] * len(matched) + [1] * len(neutral))

    rng = np.random.default_rng(SEED)
    mu = np.array([0.0, 0.0])
    log_tau = 0.0

    def logpost(mu, log_tau):
        tau = np.exp(log_tau)
        ll = -0.5 * np.sum(((deltas - mu[groups]) / tau) ** 2) - \
             len(deltas) * log_tau
        lp_mu = -0.5 * np.sum((mu / 100.0) ** 2)
        lp_tau = -np.log1p((tau / 5.0) ** 2)   # half-Cauchy(0,5)
        return ll + lp_mu + lp_tau

    cur = logpost(mu, log_tau)
    draws = []
    prop_sd = np.array([1.5, 1.5, 0.25])
    for it in range(N_ITER):
        mu_p = mu + rng.normal(0, prop_sd[:2])
        lt_p = log_tau + rng.normal(0, prop_sd[2])
        cand = logpost(mu_p, lt_p)
        if np.log(rng.uniform()) < cand - cur:
            mu, log_tau, cur = mu_p, lt_p, cand
        if it >= BURN and (it - BURN) % THIN == 0:
            draws.append((mu[0], mu[1], np.exp(log_tau)))
    draws = np.array(draws)
    mu_m, mu_n, tau = draws[:, 0], draws[:, 1], draws[:, 2]
    diff = mu_m - mu_n
    new_task = rng.normal(mu_m, tau)   # posterior predictive, new matched task

    def summ(x):
        return {
            "mean": float(np.mean(x)),
            "median": float(np.median(x)),
            "hdi_95": list(hdi(x)),
        }

    result = {
        "model": "delta_i ~ N(mu_group[i], tau^2); mu ~ N(0,100); "
                 "tau ~ HalfCauchy(0,5)",
        "seed": SEED,
        "n_iter": N_ITER, "burn": BURN, "thin": THIN,
        "n_matched_tasks": len(matched),
        "n_neutral_tasks": len(neutral),
        "observed_matched_delta_sd": float(np.std(matched, ddof=1))
        if len(matched) > 1 else None,
        "mu_matched": summ(mu_m),
        "mu_neutral": summ(mu_n),
        "difference_matched_minus_neutral": summ(diff),
        "tau_between_task_sd": summ(tau),
        "prob_mu_matched_lt_0": float(np.mean(mu_m < 0)),
        "prob_diff_lt_0": float(np.mean(diff < 0)),
        "new_matched_task_delta_predictive": summ(new_task),
        "prob_new_matched_task_delta_lt_0": float(np.mean(new_task < 0)),
        "label": "exploratory (post-hoc); primary tests remain the frozen "
                 "exact permutations in PRIMARY-RESULTS.json",
    }
    path = os.path.join(common.ANALYSIS, "BAYESIAN-RESULTS.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("Bayesian hierarchical written:", path)
    print("  mu_matched  = %.2f [%.2f, %.2f]  P<0 = %.3f" %
          (result["mu_matched"]["mean"], result["mu_matched"]["hdi_95"][0],
           result["mu_matched"]["hdi_95"][1],
           result["prob_mu_matched_lt_0"]))
    print("  mu_neutral  = %.2f [%.2f, %.2f]" %
          (result["mu_neutral"]["mean"], result["mu_neutral"]["hdi_95"][0],
           result["mu_neutral"]["hdi_95"][1]))
    print("  diff        = %.2f [%.2f, %.2f]  P<0 = %.3f" %
          (result["difference_matched_minus_neutral"]["mean"],
           result["difference_matched_minus_neutral"]["hdi_95"][0],
           result["difference_matched_minus_neutral"]["hdi_95"][1],
           result["prob_diff_lt_0"]))
    print("  tau         = %.2f [%.2f, %.2f]" %
          (result["tau_between_task_sd"]["mean"],
           result["tau_between_task_sd"]["hdi_95"][0],
           result["tau_between_task_sd"]["hdi_95"][1]))
    print("  new matched task: delta %.2f [%.2f, %.2f], P<0 = %.3f" %
          (result["new_matched_task_delta_predictive"]["mean"],
           result["new_matched_task_delta_predictive"]["hdi_95"][0],
           result["new_matched_task_delta_predictive"]["hdi_95"][1],
           result["prob_new_matched_task_delta_lt_0"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
