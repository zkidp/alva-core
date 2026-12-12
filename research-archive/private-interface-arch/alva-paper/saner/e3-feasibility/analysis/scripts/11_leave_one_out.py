#!/usr/bin/env python3
"""11: leave-one-task-out (LOO) robustness for A1 and A2.

For each task removed:
  A1: mean matched delta + two-sided exact sign-flip p (2^11 on the rest)
  A2: statistic (mean matched - mean neutral on the rest) + two-sided
      exhaustive label-permutation p (C(23,11) or C(23,12))

Shows whether the headline numbers are driven by any single task.
"""

import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def a2_stat(d_vals, k, matched_positions, n_total):
    """mean(delta selected) - mean(delta complement) over evaluable only."""
    sel = [d_vals[i] for i in matched_positions if d_vals[i] is not None]
    comp = [d_vals[i] for i in range(n_total)
            if i not in matched_positions and d_vals[i] is not None]
    if not sel or not comp:
        return None
    return sum(sel) / len(sel) - sum(comp) / len(comp)


def a2_perm_p(d_vals, k, obs):
    """Exhaustive label permutation with incremental combo sums."""
    n_total = len(d_vals)
    total_eval = sum(1 for x in d_vals if x is not None)
    total_sum = sum(x for x in d_vals if x is not None)
    c = list(range(k))
    sel_sum = sum(d_vals[i] for i in c if d_vals[i] is not None)
    n_sel = sum(1 for i in c if d_vals[i] is not None)
    valid = 0
    ge = 0
    while True:
        n_comp = total_eval - n_sel
        if n_sel and n_comp:
            comp_sum = total_sum - sel_sum
            stat = sel_sum / n_sel - comp_sum / n_comp
            valid += 1
            if abs(stat) >= abs(obs):
                ge += 1
        # successor combination with incremental sums
        i = k - 1
        while i >= 0 and c[i] == n_total - k + i:
            i -= 1
        if i < 0:
            break
        removed = c[i:]
        added = list(range(c[i] + 1, c[i] + 1 + (k - i)))
        for j in removed:
            if d_vals[j] is not None:
                sel_sum -= d_vals[j]
                n_sel -= 1
        for j in added:
            if d_vals[j] is not None:
                sel_sum += d_vals[j]
                n_sel += 1
        c[i:] = added
    return ge / float(valid) if valid else None, valid


def main():
    rows = common.read_csv_rows(os.path.join(common.ANALYSIS,
                                             "TASK-LEVEL.csv"))
    by_id = {r["task_id"]: r for r in rows}
    matched_ids = [t for t in common.TASKS if t.startswith("M")]
    neutral_ids = [t for t in common.TASKS if t.startswith("N")]
    all_ids = matched_ids + neutral_ids

    # full-data reference
    deltas_full = []
    for t in all_ids:
        r = by_id[t]
        deltas_full.append(float(r["delta_task"]) if r["evaluable"] == "True"
                           else None)
    obs_a2 = a2_stat(deltas_full, 12, set(range(12)), 24)

    # ---- A1 LOO ----
    a1_loo = []
    for t in matched_ids:
        rest = [float(by_id[x]["delta_task"]) for x in matched_ids
                if x != t and by_id[x]["evaluable"] == "True"]
        k = len(rest)
        mean_rest = sum(rest) / k
        count = 0
        for mask in range(2 ** k):
            s = 0.0
            for i, d in enumerate(rest):
                s += d if (mask >> i) & 1 else -d
            if abs(s / k) >= abs(mean_rest):
                count += 1
        a1_loo.append({
            "removed": t,
            "n_evaluable_remaining": k,
            "mean_delta": mean_rest,
            "p_two_sided": count / float(2 ** k),
        })

    # ---- A2 LOO (statistic + full permutation p) ----
    a2_loo = []
    for remove_id in all_ids:
        keep = [t for t in all_ids if t != remove_id]
        d_vals = []
        for t in keep:
            r = by_id[t]
            d_vals.append(float(r["delta_task"]) if r["evaluable"] == "True"
                          else None)
        k = 11 if remove_id.startswith("M") else 12
        # matched positions in the reduced ordering: first 11 or 12 tasks
        matched_positions = set(range(11 if remove_id.startswith("M") else 12))
        obs = a2_stat(d_vals, k, matched_positions, len(keep))
        p, valid = a2_perm_p(d_vals, k, obs)
        a2_loo.append({
            "removed": remove_id,
            "group": "matched" if remove_id.startswith("M") else "neutral",
            "statistic": obs,
            "p_two_sided": p,
            "valid_permutations": valid,
        })

    result = {
        "reference": {
            "A1_mean_delta": a1_loo[0]["mean_delta"] if False else
            sum(float(by_id[x]["delta_task"]) for x in matched_ids) / 12.0,
            "A2_statistic": obs_a2,
        },
        "A1_LOO": a1_loo,
        "A2_LOO": a2_loo,
        "note": "exploratory robustness; frozen primary tests unchanged",
    }
    path = os.path.join(common.ANALYSIS, "LOO-RESULTS.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("LOO written:", path)
    a1_means = [x["mean_delta"] for x in a1_loo]
    a1_ps = [x["p_two_sided"] for x in a1_loo]
    print("  A1 LOO mean range: %.3f .. %.3f ; p range: %.4f .. %.4f" %
          (min(a1_means), max(a1_means), min(a1_ps), max(a1_ps)))
    a2_stats = [x["statistic"] for x in a2_loo if x["statistic"] is not None]
    a2_ps = [x["p_two_sided"] for x in a2_loo if x["p_two_sided"] is not None]
    print("  A2 LOO stat range: %.3f .. %.3f ; p range: %.4f .. %.4f" %
          (min(a2_stats), max(a2_stats), min(a2_ps), max(a2_ps)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
