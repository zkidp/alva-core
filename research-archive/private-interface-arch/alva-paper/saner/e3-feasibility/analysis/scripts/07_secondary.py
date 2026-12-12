#!/usr/bin/env python3
"""07: secondary analysis (descriptive; never displaces A1/A2/B).

Blocks:
  1. churn composition (DISCOVERY / FAILED / ABORT / CHECK_FAIL /
     SUPERSEDED) by group x arm, task-level means
  2. efficiency: task-level HIGH-LOW for tool calls, mutation calls, wall
     seconds, tokens, API turns
  3. correctness: hidden-verifier pass rate by arm x group (descriptive
     only; no equivalence claim from a non-significant difference)
  4. cost telemetry + DeepSeek API price estimate
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

# DeepSeek V4-Pro pricing used for the cost estimate (USD per 1M tokens):
# cache-miss input 0.435, cache-hit input 0.003625, output 0.87.
PRICE_MISS = 0.435
PRICE_HIT = 0.003625
PRICE_OUT = 0.87


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def main():
    run_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                 "RUN-LEVEL.csv"))
    task_rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                                  "TASK-LEVEL.csv"))

    # ---------- 1. churn composition (task-level means) ----------
    cats = ["DISCOVERY", "FAILED", "ABORT", "CHECK_FAIL", "SUPERSEDED"]
    comp = {}
    for group in ("matched", "neutral"):
        for arm in ("LOW", "HIGH"):
            tasks = [r["task_id"] for r in task_rows
                     if r["group"] == group]
            task_means = []
            for t in tasks:
                tr = [r for r in run_rows
                      if r["task_id"] == t and r["arm"] == arm and
                      r["window_reached"] == "True"]
                if not tr:
                    continue
                cat_means = {}
                for c in cats:
                    vals = [float(r["churn_" + c]) for r in tr]
                    cat_means[c] = sum(vals) / len(vals)
                task_means.append(cat_means)
            agg = {}
            for c in cats:
                vals = [m[c] for m in task_means]
                agg[c] = sum(vals) / len(vals) if vals else None
            comp["%s_%s" % (group, arm)] = {
                "n_tasks_contributing": len(task_means),
                "mean_per_task": agg,
            }

    # ---------- 2. efficiency (task-level HIGH-LOW) ----------
    eff_fields = ["total_tool_calls", "mutation_calls", "wall_seconds",
                  "api_turns", "prompt_tokens", "completion_tokens",
                  "reasoning_tokens"]
    eff = {}
    for group in ("matched", "neutral"):
        tasks = [r["task_id"] for r in task_rows
                 if r["group"] == group]
        diffs = {f: [] for f in eff_fields}
        for t in tasks:
            tr = [r for r in run_rows if r["task_id"] == t]
            for f in eff_fields:
                hi = mean([float(r[f]) for r in tr if r["arm"] == "HIGH"])
                lo = mean([float(r[f]) for r in tr if r["arm"] == "LOW"])
                if hi is not None and lo is not None:
                    diffs[f].append(hi - lo)
        eff[group] = {f: (sum(v) / len(v) if v else None)
                      for f, v in diffs.items()}

    # ---------- 3. correctness (descriptive) ----------
    corr = {}
    for group in ("matched", "neutral"):
        for arm in ("LOW", "HIGH"):
            tr = [r for r in run_rows
                  if r["group"] == group and r["arm"] == arm]
            ok = sum(1 for r in tr if r["verifier_ok"] == "True")
            corr["%s_%s" % (group, arm)] = {
                "n_runs": len(tr),
                "verifier_pass_rate": ok / len(tr) if tr else None,
                "descriptive_only": True,
            }

    # ---------- 4. cost telemetry ----------
    totals = {
        "prompt_tokens": sum(float(r["prompt_tokens"]) for r in run_rows),
        "cache_hit_tokens": sum(float(r["cache_hit_tokens"]) for r in run_rows),
        "cache_miss_tokens": sum(float(r["cache_miss_tokens"]) for r in run_rows),
        "completion_tokens": sum(float(r["completion_tokens"]) for r in run_rows),
        "reasoning_tokens": sum(float(r["reasoning_tokens"]) for r in run_rows),
        "api_turns": sum(float(r["api_turns"]) for r in run_rows),
        "wall_seconds": sum(float(r["wall_seconds"]) for r in run_rows),
    }
    cost_miss = totals["cache_miss_tokens"] * PRICE_MISS / 1e6
    cost_hit = totals["cache_hit_tokens"] * PRICE_HIT / 1e6
    cost_out = totals["completion_tokens"] * PRICE_OUT / 1e6
    cost = {
        "cache_miss_input_usd": cost_miss,
        "cache_hit_input_usd": cost_hit,
        "output_usd": cost_out,
        "total_estimated_usd": cost_miss + cost_hit + cost_out,
        "pricing_note": "DeepSeek V4-Pro: miss input $0.435/M, hit input "
                        "$0.003625/M, output $0.87/M; completion_tokens "
                        "include reasoning_tokens so output cost is not "
                        "double-counted",
    }

    result = {
        "churn_composition_task_level": comp,
        "efficiency_task_level_high_minus_low": eff,
        "correctness_descriptive": corr,
        "cost_telemetry": {"totals": totals, "estimate": cost},
    }
    path = os.path.join(common.ANALYSIS, "SECONDARY-RESULTS.json")
    common.merge_json(path, "SECONDARY", result)
    print("wrote", path)
    print("cost estimate: total $%.4f (miss $%.4f, hit $%.4f, out $%.4f)" %
          (cost["total_estimated_usd"], cost_miss, cost_hit, cost_out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
