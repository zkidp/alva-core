from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import beta

from paired_ni_methods import (
    BASELINES,
    DELTA0,
    DISCORDANCES,
    MC_REPLICATES,
    NULL_DELTAS,
    POWER_DELTAS,
    SEED_DOMAIN,
    feasible,
    q_grid_for,
    score_reject,
    seed,
    wilson_upper,
)


HERE = Path(__file__).resolve().parent
PILOT_N = 240
MIN_N = 480
MAX_N = 1080
CELL = 24
Q_UPPER_ALPHA = 0.005
N_PER_Q = 3564


def wilson_lower(successes: int, total: int) -> float:
    p = successes / total
    z = 2.5758293035489004
    den = 1 + z * z / total
    center = p + z * z / (2 * total)
    spread = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return (center - spread) / den


def choose_n(m_pilot: np.ndarray) -> np.ndarray:
    upper = np.ones_like(m_pilot, dtype=float)
    below = m_pilot < PILOT_N
    upper[below] = beta.ppf(1 - Q_UPPER_ALPHA, m_pilot[below] + 1, PILOT_N - m_pilot[below])
    raw = np.ceil(N_PER_Q * upper).astype(int)
    rounded = ((raw + CELL - 1) // CELL) * CELL
    return np.clip(rounded, MIN_N, MAX_N)


def simulate(q: float, delta: float, label: str) -> dict:
    rng = np.random.default_rng(seed("ssr", q, delta, label))
    benefit = (q + delta) / 2
    harm = (q - delta) / 2
    first = rng.multinomial(PILOT_N, [benefit, harm, 1 - q], size=MC_REPLICATES)
    b = first[:, 0].astype(float)
    h = first[:, 1].astype(float)
    final_n = choose_n((b + h).astype(int))
    reject = np.zeros(MC_REPLICATES, dtype=bool)
    distribution = {}
    for n in np.unique(final_n):
        idx = np.flatnonzero(final_n == n)
        rest = rng.multinomial(int(n - PILOT_N), [benefit, harm, 1 - q], size=len(idx))
        bt = b[idx] + rest[:, 0]
        ht = h[idx] + rest[:, 1]
        reject[idx] = score_reject(int(n), bt + ht, bt, True)
        distribution[str(int(n))] = int(len(idx))
    count = int(reject.sum())
    return {
        "paired_total_discordance": q,
        "true_delta_C": delta,
        "replicates": MC_REPLICATES,
        "rejections": count,
        "estimate": count / MC_REPLICATES,
        "wilson_99pct_lower": wilson_lower(count, MC_REPLICATES),
        "wilson_99pct_upper": wilson_upper(count, MC_REPLICATES),
        "mean_final_N": float(final_n.mean()),
        "minimum_final_N": int(final_n.min()),
        "maximum_final_N": int(final_n.max()),
        "final_N_distribution": distribution,
    }


def main() -> None:
    type_i_unique = {}
    type_i_rows = []
    for delta in NULL_DELTAS:
        for q in q_grid_for(delta):
            key = (q, delta)
            if key not in type_i_unique:
                type_i_unique[key] = simulate(q, delta, "type-i")
            for baseline in BASELINES:
                if feasible(baseline, q, delta):
                    type_i_rows.append({"baseline_correctness": baseline, **type_i_unique[key]})
    worst = max(type_i_rows, key=lambda x: x["wilson_99pct_upper"])
    power_rows = []
    for delta in POWER_DELTAS:
        for q in DISCORDANCES:
            power_rows.append(simulate(q, delta, "power"))
    primary = [x for x in power_rows if x["true_delta_C"] == 0.0]
    minimum_primary = min(primary, key=lambda x: x["wilson_99pct_lower"])
    valid = (
        worst["estimate"] <= 0.05
        and worst["wilson_99pct_upper"] <= 0.0525
        and minimum_primary["wilson_99pct_lower"] >= 0.90
    )
    result = {
        "schema": "alva.eco-00r.blinded-ssr-validation.v1",
        "status": "PASS" if valid else "REJECTED",
        "rule": {
            "internal_pilot_pairs": PILOT_N,
            "blinded_statistic": "total paired discordance only; benefit and harm are summed before inspection",
            "discordance_upper_bound": "one-sided 99.5% exact Clopper-Pearson upper bound",
            "sample_size_mapping": "ceil to 24-cell multiple of 3564 * discordance_upper_bound, clamped to [480,1080]",
            "minimum_N": MIN_N,
            "maximum_N": MAX_N,
            "all_internal_pilot_pairs_retained": True,
            "treatment_direction_inspected": False,
            "efficiency_effect_inspected": False,
        },
        "worst_case_type_i": worst,
        "minimum_primary_power": minimum_primary,
        "type_i_grid": type_i_rows,
        "power_grid": power_rows,
        "provider_model_calls": 0,
        "input_token_calls": 0,
        "treatment_runs": 0,
    }
    (HERE / "BLINDED-SSR-VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
