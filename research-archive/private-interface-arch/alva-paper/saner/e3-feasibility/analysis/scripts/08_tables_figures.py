#!/usr/bin/env python3
"""08: TABLE-E3.md + the four core figures.

Figures:
  E3-1 task-level paired churn (delta HIGH-LOW per task)
  E3-2 matched vs neutral delta distribution (A2 visual)
  E3-3 Guardrail B task-level reach-rate deltas
  E3-4 churn category decomposition (matched LOW vs HIGH)
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def load():
    run_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                 "RUN-LEVEL.csv"))
    task_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                  "TASK-LEVEL.csv"))
    primary = common.read_json(os.path.join(common.ANALYSIS,
                                            "PRIMARY-RESULTS.json"))
    secondary = common.read_json(os.path.join(common.ANALYSIS,
                                              "SECONDARY-RESULTS.json"))
    return run_rows, task_rows, primary, secondary


def sesoi(task_rows):
    matched = [r for r in task_rows if r["group"] == "matched" and
               r["evaluable"] == "True"]
    lo = [float(r["LOW_churn_mean"]) for r in matched]
    hi = [float(r["HIGH_churn_mean"]) for r in matched]
    mean_lo = sum(lo) / len(lo) if lo else None
    mean_hi = sum(hi) / len(hi) if hi else None
    if mean_lo is None or mean_hi is None:
        return None
    diff = mean_lo - mean_hi
    rel = diff / mean_lo if mean_lo else None
    return {
        "n_matched_evaluable": len(matched),
        "mean_LOW_churn": mean_lo,
        "mean_HIGH_churn": mean_hi,
        "absolute_reduction": diff,
        "relative_reduction": rel,
        "cond_abs_ge_1_call": diff >= 1.0,
        "cond_rel_ge_25pct": rel is not None and rel >= 0.25,
        "practically_meaningful": (diff >= 1.0 and rel is not None and
                                   rel >= 0.25),
    }


def fig_e31(task_rows):
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ids = [r["task_id"] for r in task_rows]
    xs = list(range(len(task_rows)))
    for r, x in zip(task_rows, xs):
        if r["evaluable"] == "True":
            y = float(r["delta_task"])
            color = "#d1495b" if r["group"] == "matched" else "#4b8bc0"
            ax.scatter([x], [y], color=color, s=52, zorder=3)
        else:
            ax.scatter([x], [0], color="none", edgecolors="gray",
                       marker="o", s=52, zorder=3)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels(ids, rotation=90, fontsize=7)
    ax.set_ylabel("delta_task = HIGH churn - LOW churn")
    ax.set_title("E3-1: task-level paired churn (negative = HIGH lower churn)")
    import matplotlib.patches as mpatches
    ax.legend(handles=[
        mpatches.Patch(color="#d1495b", label="matched"),
        mpatches.Patch(color="#4b8bc0", label="neutral"),
        mpatches.Patch(facecolor="none", edgecolor="gray",
                       label="non-evaluable"),
    ], fontsize=8, loc="lower right")
    fig.tight_layout()
    return fig


def fig_e32(task_rows):
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    matched = [float(r["delta_task"]) for r in task_rows
               if r["group"] == "matched" and r["evaluable"] == "True"]
    neutral = [float(r["delta_task"]) for r in task_rows
               if r["group"] == "neutral" and r["evaluable"] == "True"]
    bp = ax.boxplot([matched, neutral], positions=[1, 2], widths=0.45,
                    patch_artist=True, showfliers=False)
    for patch, col in zip(bp["boxes"], ["#d1495b", "#4b8bc0"]):
        patch.set_facecolor(col)
        patch.set_alpha(0.55)
    for x, vals, col in zip([1, 2], [matched, neutral],
                            ["#a52a3a", "#2f5f8a"]):
        ax.scatter([x] * len(vals), vals, color=col, s=30, zorder=3,
                   alpha=0.9)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks([1, 2])
    ax.set_xticklabels(["matched (M01-M12)", "neutral (N01-N12)"])
    ax.set_ylabel("delta_task (HIGH - LOW churn)")
    ax.set_title("E3-2: matched vs neutral delta (A2)")
    fig.tight_layout()
    return fig


def fig_e33(task_rows):
    fig, ax = plt.subplots(figsize=(11, 4.0))
    ids = [r["task_id"] for r in task_rows]
    xs = list(range(len(task_rows)))
    for r, x in zip(task_rows, xs):
        y = float(r["HIGH_reach_rate"]) - float(r["LOW_reach_rate"])
        color = "#d1495b" if r["group"] == "matched" else "#4b8bc0"
        ax.scatter([x], [y], color=color, s=52, zorder=3)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels(ids, rotation=90, fontsize=7)
    ax.set_ylabel("B_delta = reach_HIGH - reach_LOW")
    ax.set_title("E3-3: Guardrail B task-level reach-rate deltas")
    fig.tight_layout()
    return fig


def fig_e34(secondary):
    comp = secondary["SECONDARY"]["churn_composition_task_level"]
    cats = ["DISCOVERY", "FAILED", "ABORT", "CHECK_FAIL", "SUPERSEDED"]
    lo = [comp["matched_LOW"]["mean_per_task"].get(c, 0) for c in cats]
    hi = [comp["matched_HIGH"]["mean_per_task"].get(c, 0) for c in cats]
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    x = list(range(len(cats)))
    w = 0.38
    ax.bar([i - w / 2 for i in x], lo, width=w, color="#4b8bc0",
           label="LOW")
    ax.bar([i + w / 2 for i in x], hi, width=w, color="#d1495b",
           label="HIGH")
    ax.set_xticks(x)
    ax.set_xticklabels(cats)
    ax.set_ylabel("mean per-task churn calls (matched)")
    ax.set_title("E3-4: churn category decomposition (matched tasks)")
    ax.legend()
    fig.tight_layout()
    return fig


def main():
    run_rows, task_rows, primary, secondary = load()
    figs = os.path.join(common.ANALYSIS, "figures")
    os.makedirs(figs, exist_ok=True)

    for name, fn in [
        ("E3-1_task_paired_churn.png", lambda: fig_e31(task_rows)),
        ("E3-2_matched_vs_neutral_delta.png", lambda: fig_e32(task_rows)),
        ("E3-3_guardrail_B.png", lambda: fig_e33(task_rows)),
        ("E3-4_churn_composition.png", lambda: fig_e34(secondary)),
    ]:
        fig = fn()
        fig.savefig(os.path.join(figs, name), dpi=150)
        plt.close(fig)
        print("wrote", os.path.join(figs, name))

    s = sesoi(task_rows)
    a1 = primary.get("A1", {})
    a2 = primary.get("A2", {})
    b = primary.get("B", {})
    cost = secondary["SECONDARY"]["cost_telemetry"]["estimate"]
    corr = secondary["SECONDARY"]["correctness_descriptive"]

    lines = [
        "# E3 headline results (frozen analysis)",
        "",
        "Status: confirmatory analysis of the 96 formal runs "
        "(all attempt 1, termination=OK, integrity PASS). "
        "Pre-registered hash `7e8c3941...` (alva-core `cdb55a5`).",
        "",
        "## Four-cell verdict",
        "",
        "| condition | result |",
        "|---|---|",
        "| A1 direction / exact sign-flip test | mean Δ = %.3f, median = %.3f, p = %.4f (two-sided, %d permutations) |" %
        (a1.get("mean_delta"), a1.get("median_delta_descriptive_only"),
         a1.get("p_two_sided_sign_flip"), a1.get("n_permutations")),
        "| A2 specificity test | statistic = %.3f, p = %.4f (two-sided, %d valid permutations) |" %
        (a2.get("statistic"), a2.get("p_two_sided"),
         a2.get("n_permutations_valid")),
        "| Guardrail B comparable | task-level mean B_delta = %.3f, median = %.3f, sign-test p = %.4f |" %
        (b["task_level"]["mean_B_delta"], b["task_level"]["median_B_delta"],
         b["task_level"]["sign_test_p_two_sided"]),
        "| SESOI (≥1 call AND ≥25%% on matched) | absolute reduction = %.3f calls (≥1: %s), relative = %.1f%% (≥25%%: %s) -> %s |" %
        (s["absolute_reduction"], s["cond_abs_ge_1_call"],
         100 * s["relative_reduction"], s["cond_rel_ge_25pct"],
         "MEETS" if s["practically_meaningful"] else "NOT MEET"),
        "",
        "## Key numbers",
        "",
        "- A1 evaluable matched tasks: %d / %d (non-evaluable: %s)" %
        (a1.get("evaluable_matched_tasks"),
         a1.get("prespecified_matched_tasks"),
         a1.get("non_evaluable_task_ids") or "none"),
        "- A2 evaluable tasks: %d / %d (non-evaluable: %s)" %
        (a2.get("evaluable_tasks"), a2.get("prespecified_tasks"),
         a2.get("non_evaluable_task_ids") or "none"),
        "- Guardrail B run-level P(window|arm,group): " + ", ".join(
            "%s=%.2f[%.2f,%.2f]" % (k.replace("_", "-"),
                                    v["p_window_reached"],
                                    v["clopper_pearson_95"][0],
                                    v["clopper_pearson_95"][1])
            for k, v in b["run_level_descriptive"].items()),
        "- Hidden-verifier pass rate: " + ", ".join(
            "%s=%.2f" % (k.replace("_", "-"), v["verifier_pass_rate"])
            for k, v in corr.items()),
        "- Estimated API cost: $%.4f total (96 runs)" %
        cost["total_estimated_usd"],
        "",
        "## SESOI detail (matched, task-level conditional means)",
        "",
        "```text",
        "mean LOW matched churn  = %.4f" % s["mean_LOW_churn"],
        "mean HIGH matched churn = %.4f" % s["mean_HIGH_churn"],
        "absolute reduction      = %.4f calls" % s["absolute_reduction"],
        "relative reduction      = %.1f%%" % (100 * s["relative_reduction"]),
        "practically meaningful  = %s" % s["practically_meaningful"],
        "```",
        "",
        "Interpretation rule (frozen): 'HIGH reduces churn' is NOT claimed "
        "from A1 alone; the granularity-specific claim requires A2 with "
        "Guardrail B comparable across arms.",
        "",
        "## Figures",
        "",
        "- `figures/E3-1_task_paired_churn.png`",
        "- `figures/E3-2_matched_vs_neutral_delta.png`",
        "- `figures/E3-3_guardrail_B.png`",
        "- `figures/E3-4_churn_composition.png`",
        "",
    ]
    with open(os.path.join(common.ANALYSIS, "TABLE-E3.md"),
              "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("wrote TABLE-E3.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
