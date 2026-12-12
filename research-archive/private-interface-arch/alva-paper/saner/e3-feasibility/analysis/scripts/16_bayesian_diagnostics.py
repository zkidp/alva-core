#!/usr/bin/env python3
"""16: Bayesian hierarchical diagnostics (prior sensitivity, sampler
diagnostics, posterior predictive checks).

Companion to 09. Checks that the tau posterior is not prior-dominated,
that the sampler converged (split-R-hat, bulk ESS, acceptance), and that
the model reproduces the observed matched-task dispersion (PPC).

Reported for the paper's robustness appendix; the primary tests remain the
frozen exact permutations (PRIMARY-RESULTS.json).
"""

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def logpost(deltas, groups, mu, log_tau, prior):
    tau = np.exp(log_tau)
    ll = -0.5 * np.sum(((deltas - mu[groups]) / tau) ** 2) - \
         len(deltas) * log_tau
    lp_mu = -0.5 * np.sum((mu / prior["mu_sd"]) ** 2)
    kind = prior["tau_kind"]
    if kind == "hcauchy":
        lp_tau = -np.log1p((tau / prior["tau_scale"]) ** 2)
    elif kind == "hnormal":
        lp_tau = -0.5 * (tau / prior["tau_sd"]) ** 2
    elif kind == "uniform":
        lo, hi = prior["tau_lo"], prior["tau_hi"]
        lp_tau = 0.0 if lo <= tau <= hi else -np.inf
    else:
        raise ValueError(kind)
    return ll + lp_mu + lp_tau


def run_chain(deltas, groups, prior, seed, n_iter=60000, burn=10000,
              thin=5):
    rng = np.random.default_rng(seed)
    mu = np.array([0.0, 0.0])
    log_tau = np.log(3.0)
    cur = logpost(deltas, groups, mu, log_tau, prior)
    acc = 0
    draws = []
    prop = np.array([1.5, 1.5, 0.25])
    for it in range(n_iter):
        mu_p = mu + rng.normal(0, prop[:2])
        lt_p = log_tau + rng.normal(0, prop[2])
        cand = logpost(deltas, groups, mu_p, lt_p, prior)
        if np.log(rng.uniform()) < cand - cur:
            mu, log_tau, cur = mu_p, lt_p, cand
            acc += 1
        if it >= burn and (it - burn) % thin == 0:
            draws.append((mu[0], mu[1], np.exp(log_tau)))
    return np.array(draws), acc / float(n_iter)


def split_rhat(chains):
    """chains: list of 1-D arrays (per parameter). Split-R-hat."""
    n_chains = len(chains)
    halves = []
    for c in chains:
        n = len(c)
        halves.append(c[:n // 2])
        halves.append(c[n // 2:])
    m = len(halves[0])
    means = np.array([np.mean(h) for h in halves])
    var_w = np.array([np.var(h, ddof=1) for h in halves])
    W = np.mean(var_w)
    B = m * np.var(means, ddof=1)
    var_est = (m - 1) / m * W + B / m
    return float(np.sqrt(var_est / W))


def bulk_ess(x):
    """Geyer initial-positive-sequence ESS."""
    x = x - np.mean(x)
    n = len(x)
    ac = np.correlate(x, x, mode="full")[n - 1:]
    ac /= ac[0]
    rho = ac[1:]
    s = 0.0
    for k in range(0, len(rho) - 1, 2):
        if rho[k] + rho[k + 1] <= 0:
            break
        s += rho[k] + rho[k + 1]
    ess = n / (1.0 + 2.0 * s)
    return float(ess)


def hdi(samples, mass=0.95):
    s = np.sort(samples)
    n = len(s)
    width = int(np.floor(mass * n))
    if width < 1:
        return (float(s[0]), float(s[-1]))
    diffs = s[width:] - s[: n - width]
    idx = int(np.argmin(diffs))
    return (float(s[idx]), float(s[idx + width]))


def summ(x):
    return {"mean": float(np.mean(x)), "median": float(np.median(x)),
            "hdi_95": list(hdi(x))}


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    matched = [float(r["delta_task"]) for r in rows
               if r["group"] == "matched" and r["evaluable"] == "True"]
    neutral = [float(r["delta_task"]) for r in rows
               if r["group"] == "neutral" and r["evaluable"] == "True"]
    deltas = np.array(matched + neutral, dtype=float)
    groups = np.array([0] * len(matched) + [1] * len(neutral))

    primary_prior = {"tau_kind": "hcauchy", "tau_scale": 5.0, "mu_sd": 100.0}

    # ---- sampler diagnostics: 4 chains, split-R-hat + bulk ESS ----
    chains = {p: [] for p in ("mu_m", "mu_n", "tau")}
    accs = []
    for c in range(4):
        draws, acc = run_chain(deltas, groups, primary_prior, seed=100 + c)
        accs.append(acc)
        chains["mu_m"].append(draws[:, 0])
        chains["mu_n"].append(draws[:, 1])
        chains["tau"].append(draws[:, 2])
    diag = {}
    for p in chains:
        diag[p] = {
            "split_rhat": split_rhat(chains[p]),
            "bulk_ess": bulk_ess(np.concatenate(chains[p])),
        }
    diag["acceptance_rate_mean"] = float(np.mean(accs))
    diag["note"] = "random-walk Metropolis: no divergences concept; " \
                   "acceptance + ESS reported instead"

    # ---- prior sensitivity ----
    priors = {
        "primary_hcauchy5_mu100": primary_prior,
        "hcauchy2": {"tau_kind": "hcauchy", "tau_scale": 2.0, "mu_sd": 100.0},
        "hnormal10": {"tau_kind": "hnormal", "tau_sd": 10.0, "mu_sd": 100.0},
        "mu_sd10": {"tau_kind": "hcauchy", "tau_scale": 5.0, "mu_sd": 10.0},
        "uniform_tau": {"tau_kind": "uniform", "tau_lo": 0.0, "tau_hi": 30.0,
                        "mu_sd": 100.0},
    }
    sens = {}
    for name, prior in priors.items():
        draws, acc = run_chain(deltas, groups, prior, seed=42,
                               n_iter=80000, burn=15000, thin=5)
        sens[name] = {
            "mu_matched": summ(draws[:, 0]),
            "mu_neutral": summ(draws[:, 1]),
            "tau": summ(draws[:, 2]),
            "prob_mu_matched_lt_0": float(np.mean(draws[:, 0] < 0)),
            "acceptance": acc,
        }

    # ---- posterior predictive checks (primary prior) ----
    draws = np.concatenate([np.column_stack((chains["mu_m"][c],
                                             chains["mu_n"][c],
                                             chains["tau"][c]))
                            for c in range(4)])
    rng = np.random.default_rng(20260828)
    obs_mean = float(np.mean(matched))
    obs_sd = float(np.std(matched, ddof=1))
    rep_means, rep_sds = [], []
    for mu_m, mu_n, tau in draws:
        rep = rng.normal(mu_m, tau, size=len(matched))
        rep_means.append(rep.mean())
        rep_sds.append(rep.std(ddof=1))
    rep_means = np.asarray(rep_means)
    rep_sds = np.asarray(rep_sds)

    def ppp(rep, obs):
        le = float(np.mean(rep <= obs))
        return {"observed": obs, "ppp_le": le,
                "ppp_ge": float(np.mean(rep >= obs)),
                "two_sided": 2.0 * min(le, 1.0 - le)}

    ppc = {
        "matched_task_count": len(matched),
        "test_statistic_mean": ppp(rep_means, obs_mean),
        "test_statistic_sd": ppp(rep_sds, obs_sd),
        "note": "Bayesian posterior predictive p-values; extreme (near 0 or "
                "1) would indicate model misfit",
    }

    result = {
        "sampler_diagnostics": diag,
        "prior_sensitivity": sens,
        "posterior_predictive_checks": ppc,
        "observed": {"matched_mean": obs_mean, "matched_sd": obs_sd},
        "label": "exploratory robustness for the Bayesian hierarchical "
                 "analysis (09); primary tests unchanged",
    }
    path = os.path.join(common.ANALYSIS, "BAYESIAN-DIAGNOSTICS.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("Bayesian diagnostics written:", path)
    for p, v in diag.items():
        if p != "acceptance_rate_mean" and p != "note":
            print("  %s: R-hat=%.4f  ESS=%.0f" % (p, v["split_rhat"],
                                                  v["bulk_ess"]))
    print("  acceptance mean: %.3f" % diag["acceptance_rate_mean"])
    print("  prior sensitivity tau median: " + ", ".join(
        "%s=%.2f" % (k, v["tau"]["median"]) for k, v in sens.items()))
    print("  prior sensitivity P(mu_matched<0): " + ", ".join(
        "%s=%.3f" % (k, v["prob_mu_matched_lt_0"]) for k, v in sens.items()))
    print("  PPC mean ppp=%.3f (two-sided); SD ppp=%.3f (two-sided)" %
          (ppc["test_statistic_mean"]["two_sided"],
           ppc["test_statistic_sd"]["two_sided"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
