from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import beta

from paired_ni_methods import (
    ALPHA,
    BASELINES,
    DELTA0,
    HERE,
    MC_REPLICATES,
    NULL_DELTAS,
    feasible,
    q_grid_for,
    seed,
    wilson_upper,
)


def simulate(method: str, n: int, q: float, delta: float, critical: int | None = None) -> dict:
    benefit = (q + delta) / 2
    harm = (q - delta) / 2
    rng = np.random.default_rng(seed("benchmark", method, n, q, delta))
    draws = rng.multinomial(n, [benefit, harm, 1 - q], size=MC_REPLICATES)
    b = draws[:, 0]
    h = draws[:, 1]
    if method == "CURRENT_BONFERRONI_CP":
        lower = np.zeros(n + 1)
        upper = np.ones(n + 1)
        k = np.arange(1, n + 1)
        lower[1:] = beta.ppf(ALPHA / 2, k, n - k + 1)
        k = np.arange(n)
        upper[:-1] = beta.ppf(1 - ALPHA / 2, k + 1, n - k)
        rejected = lower[b] - upper[h] > DELTA0
    else:
        assert critical is not None
        rejected = b - h >= critical
    count = int(rejected.sum())
    return {
        "paired_total_discordance": q,
        "true_delta_C": delta,
        "replicates": MC_REPLICATES,
        "rejections": count,
        "estimate": count / MC_REPLICATES,
        "wilson_99pct_upper": wilson_upper(count, MC_REPLICATES),
    }


def grid(method: str, n: int, critical: int | None = None) -> tuple[list[dict], dict]:
    unique = {}
    rows = []
    for delta in NULL_DELTAS:
        for q in q_grid_for(delta):
            if (q, delta) not in unique:
                unique[(q, delta)] = simulate(method, n, q, delta, critical)
            for baseline in BASELINES:
                if feasible(baseline, q, delta):
                    rows.append({"baseline_correctness": baseline, **unique[(q, delta)]})
    return rows, max(rows, key=lambda x: x["wilson_99pct_upper"])


def main() -> None:
    cp_path = HERE / "BONFERRONI-CP-REPRODUCTION.json"
    cp = json.loads(cp_path.read_text(encoding="utf-8"))
    cp_rows, cp_worst = grid("CURRENT_BONFERRONI_CP", 1811)
    cp["type_i_grid"] = cp_rows
    cp["worst_case_type_i"] = cp_worst
    cp_path.write_text(json.dumps(cp, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    exact_path = HERE / "UNCONDITIONAL-EXACT-VALIDATION.json"
    exact = json.loads(exact_path.read_text(encoding="utf-8"))
    rows, worst = grid("UNCONDITIONAL_EXACT_PAIRED_NI", exact["N_correctness_NI"], exact["selected_critical_sum"])
    exact["type_i_grid"] = rows
    exact["worst_case_type_i"] = worst
    exact_path.write_text(json.dumps(exact, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
