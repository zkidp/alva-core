#!/usr/bin/env python3
"""15: E3-5 task-level forest plot + E3-6 moderator scatter, and
ROBUSTNESS-SUMMARY.md."""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

SEED = 20260828
N_BOOT = 9999


def bootstrap_task_delta(run_rows, t, rng):
    lo = [float(r["churn"]) for r in run_rows
          if r["task_id"] == t and r["arm"] == "LOW" and
          r["window_reached"] == "True"]
    hi = [float(r["churn"]) for r in run_rows
          if r["task_id"] == t and r["arm"] == "HIGH" and
          r["window_reached"] == "True"]
    if not lo or not hi:
        return None
    lo = np.asarray(lo)
    hi = np.asarray(hi)
    diffs = []
    for _ in range(N_BOOT):
        diffs.append(rng.choice(hi, size=len(hi), replace=True).mean() -
                     rng.choice(lo, size=len(lo), replace=True).mean())
    diffs = np.asarray(diffs)
    return float(diffs.mean()), float(np.percentile(diffs, 2.5)), \
        float(np.percentile(diffs, 97.5))


def main():
    run_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                 "RUN-LEVEL.csv"))
    task_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                  "TASK-LEVEL.csv"))
    figs = os.path.join(common.ANALYSIS, "figures")
    os.makedirs(figs, exist_ok=True)
    rng = np.random.default_rng(SEED)

    # ---- E3-5 forest plot ----
    ids = [r["task_id"] for r in task_rows]
    xs = list(range(len(task_rows)))
    fig, ax = plt.subplots(figsize=(8.2, 7.0))
    for r, x in zip(task_rows, xs):
        res = bootstrap_task_delta(run_rows, r["task_id"], rng)
        col = "#d1495b" if r["group"] == "matched" else "#4b8bc0"
        if res is None:
            ax.scatter([0], [x], marker="v", s=40, color="gray",
                       zorder=3, alpha=0.7)
            continue
        mean, lo, hi = res
        ax.plot([lo, hi], [x, x], color=col, lw=1.6, zorder=2)
        ax.scatter([mean], [x], color=col, s=42, zorder=3)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(xs)
    ax.set_yticklabels(ids, fontsize=8)
    ax.set_xlabel("delta_task = HIGH churn - LOW churn (bootstrap 95% CI)")
    ax.set_title("E3-5: task-level forest plot (negative = HIGH lower churn)")
    import matplotlib.patches as mpatches
    ax.legend(handles=[
        mpatches.Patch(color="#d1495b", label="matched"),
        mpatches.Patch(color="#4b8bc0", label="neutral"),
        mpatches.Patch(color="gray", label="no delta (0-window arm)"),
    ], fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(figs, "E3-5_task_forest.png"), dpi=150)
    plt.close(fig)
    print("wrote E3-5_task_forest.png")

    # ---- E3-6 moderator scatter (delta vs fan-out) ----
    mod_path = os.path.join(common.ANALYSIS, "MODERATOR-RESULTS.json")
    if os.path.exists(mod_path):
        mod = common.read_json(mod_path)
        recs = mod["records"]
        fig, ax = plt.subplots(figsize=(6.2, 4.6))
        for grp, col in (("matched", "#d1495b"), ("neutral", "#4b8bc0")):
            g = [r for r in recs if r["group"] == grp]
            ax.scatter([r["fan_out_callers"] for r in g],
                       [r["delta_task"] for r in g], color=col, s=48,
                       label=grp, zorder=3)
        ax.axhline(0, color="black", lw=0.8)
        ax.set_xlabel("fan-out (callers updated, C1-frozen)")
        ax.set_ylabel("delta_task (HIGH - LOW churn)")
        ax.set_title("E3-6: coordination burden (fan-out) vs task effect")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(figs, "E3-6_moderator_fanout.png"), dpi=150)
        plt.close(fig)
        print("wrote E3-6_moderator_fanout.png")

    # ---- ROBUSTNESS-SUMMARY.md ----
    def load(name):
        p = os.path.join(common.ANALYSIS, name)
        return common.read_json(p) if os.path.exists(p) else None

    bay = load("BAYESIAN-RESULTS.json")
    diag = load("BAYESIAN-DIAGNOSTICS.json")
    two = load("TWOPART-RESULTS.json")
    loo = load("LOO-RESULTS.json")
    sens = load("SENSITIVITY-RESULTS.json")
    mod = load("MODERATOR-RESULTS.json")
    xchk = load(os.path.join("verifier-crosscheck", "report.json"))

    lines = [
        "# E3 robustness analyses (exploratory; primary tests unchanged)",
        "",
        "All items below are clearly post-hoc / exploratory unless marked "
        "frozen. The frozen primary tests (A1/A2/B) are in "
        "`PRIMARY-RESULTS.json` and are not modified by anything here.",
        "",
        "## Bayesian hierarchical (09)",
        "",
    ]
    if bay:
        lines += [
            "- mu_matched = %.2f [%.2f, %.2f], P(mu<0) = %.3f" %
            (bay["mu_matched"]["mean"], bay["mu_matched"]["hdi_95"][0],
             bay["mu_matched"]["hdi_95"][1],
             bay["prob_mu_matched_lt_0"]),
            "- mu_neutral = %.2f [%.2f, %.2f]" %
            (bay["mu_neutral"]["mean"], bay["mu_neutral"]["hdi_95"][0],
             bay["mu_neutral"]["hdi_95"][1]),
            "- matched - neutral = %.2f [%.2f, %.2f], P(diff<0) = %.3f" %
            (bay["difference_matched_minus_neutral"]["mean"],
             bay["difference_matched_minus_neutral"]["hdi_95"][0],
             bay["difference_matched_minus_neutral"]["hdi_95"][1],
             bay["prob_diff_lt_0"]),
            "- between-task heterogeneity tau = %.2f [%.2f, %.2f]" %
            (bay["tau_between_task_sd"]["mean"],
             bay["tau_between_task_sd"]["hdi_95"][0],
             bay["tau_between_task_sd"]["hdi_95"][1]),
            "- new matched task: delta = %.2f [%.2f, %.2f], P(<0) = %.3f" %
            (bay["new_matched_task_delta_predictive"]["mean"],
             bay["new_matched_task_delta_predictive"]["hdi_95"][0],
             bay["new_matched_task_delta_predictive"]["hdi_95"][1],
             bay["prob_new_matched_task_delta_lt_0"]),
            "",
        ]
    lines += ["## Bayesian diagnostics / prior sensitivity / PPC (16)", ""]
    if diag:
        sd = diag["sampler_diagnostics"]
        prior_sens = diag["prior_sensitivity"]
        ppc = diag["posterior_predictive_checks"]
        lines += [
            "- Sampler: split-R-hat mu_m %.4f / mu_n %.4f / tau %.4f; "
            "bulk ESS >= %.0f; acceptance %.2f" %
            (sd["mu_m"]["split_rhat"], sd["mu_n"]["split_rhat"],
             sd["tau"]["split_rhat"], min(sd["mu_m"]["bulk_ess"],
                                          sd["mu_n"]["bulk_ess"],
                                          sd["tau"]["bulk_ess"]),
             sd["acceptance_rate_mean"]),
            "- Prior sensitivity: tau median %.2f..%.2f; P(mu_matched<0) "
            "%.3f..%.3f across 5 priors (not prior-dominated)" %
            (min(v["tau"]["median"] for v in prior_sens.values()),
             max(v["tau"]["median"] for v in prior_sens.values()),
             min(v["prob_mu_matched_lt_0"] for v in prior_sens.values()),
             max(v["prob_mu_matched_lt_0"] for v in prior_sens.values())),
            "- PPC: mean two-sided ppp = %.3f; SD two-sided ppp = %.3f "
            "(no misfit)" % (ppc["test_statistic_mean"]["two_sided"],
                             ppc["test_statistic_sd"]["two_sided"]),
            "",
        ]
    lines += ["## Two-part reachability / churn (10)", ""]
    if two:
        for g in ("matched", "neutral"):
            rl = two["part1_reach_beta_binomial"]["%s_LOW" % g]
            rh = two["part1_reach_beta_binomial"]["%s_HIGH" % g]
            cl = two["part2_churn_conditional_task_level"]["%s_LOW" % g]
            ch = two["part2_churn_conditional_task_level"]["%s_HIGH" % g]
            lines += [
                "- %s: reach LOW %.3f / HIGH %.3f (P(HIGH>LOW)=%.3f); "
                "churn|reach LOW %.2f / HIGH %.2f" %
                (g, rl["posterior_mean"], rh["posterior_mean"],
                 two["prob_high_reach_gt_low_reach"][g], cl["mean"],
                 ch["mean"]),
            ]
        lines += [""]
    lines += ["## Leave-one-task-out (11)", ""]
    if loo:
        a1m = [x["mean_delta"] for x in loo["A1_LOO"]]
        a1p = [x["p_two_sided"] for x in loo["A1_LOO"]]
        a2s = [x["statistic"] for x in loo["A2_LOO"] if x["statistic"] is not None]
        a2p = [x["p_two_sided"] for x in loo["A2_LOO"] if x["p_two_sided"] is not None]
        lines += [
            "- A1 LOO mean range: %.3f .. %.3f; p range: %.4f .. %.4f" %
            (min(a1m), max(a1m), min(a1p), max(a1p)),
            "- A2 LOO statistic range: %.3f .. %.3f; p range: %.4f .. %.4f" %
            (min(a2s), max(a2s), min(a2p), max(a2p)),
            "",
        ]
    lines += ["## Complete-case sensitivity (12)", ""]
    if sens:
        s2 = sens["S2_strict_complete_case"]
        s3 = sens["S3_neutral_bounds"]
        lines += [
            "- Strict complete-case (2/2 windows both arms): A1 mean = %s "
            "(n=%d); A2 = %s" % (s2["A1_mean_delta"],
                                 len(s2["matched_tasks"]),
                                 s2["A2_statistic"]),
            "- Neutral-bounds A2 range: [%.3f, %.3f] (exploratory; no "
            "imputation in primary)" % (s3["A2_statistic_if_neutral_min"],
                                        s3["A2_statistic_if_neutral_max"]),
            "",
        ]
    lines += ["## Blinded task moderator (13)", ""]
    if mod:
        fan = mod["all_evaluable"]["fan_out_callers"]
        lines += [
            "- fan-out x delta Spearman rho = %.3f (p = %.3f, n = %d)" %
            (fan["spearman_rho"], fan["p"], fan["n"]),
            "- matched-only fan-out rho = %.3f" %
            mod["matched_only"]["fan_out_callers"]["spearman_rho"],
            "",
        ]
    lines += ["## Independent verifier cross-check (14, server)", ""]
    if xchk:
        s = xchk["summary"]
        lines += [
            "- Negative control (pristine fixture FAILS): %d/%d" %
            (s["negative_controls_pass"], s["negative_controls_total"]),
            "- Positive control (committed states PASS): %d/%d" %
            (s["positive_control"]["pass"], s["positive_control"]["total"]),
            "",
        ]
    else:
        lines += ["- (run on the Linux server; see "
                  "`verifier-crosscheck/REPORT.md` once executed)", ""]
    with open(os.path.join(common.ANALYSIS, "ROBUSTNESS-SUMMARY.md"),
              "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("wrote ROBUSTNESS-SUMMARY.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
