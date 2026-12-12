from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import beta, norm


HERE = Path(__file__).resolve().parent
SEED_DOMAIN = "ALVA-ECO-00-CORRECTNESS-NI-V1"
ALPHA = 0.05
MARGIN = -0.05
TARGET_POWER = 0.90
REPLICATES = 200_000
BASELINE_GRID = [0.10, 0.20, 0.30, 0.40, 0.50]
DISCORDANCE_GRID = [0.05, 0.10, 0.15, 0.20, 0.30]
DELTA_GRID = [0.00, 0.05, -0.02]
MAX_N = 2400


def seed(n: int, discordance: float, delta: float) -> int:
    text = f"{SEED_DOMAIN}|{n}|{discordance:.6f}|{delta:.6f}"
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def interval_tables(n: int) -> tuple[np.ndarray, np.ndarray]:
    lower_benefit = np.zeros(n + 1)
    upper_harm = np.ones(n + 1)
    k = np.arange(1, n + 1)
    lower_benefit[1:] = beta.ppf(ALPHA / 2, k, n - k + 1)
    k = np.arange(0, n)
    upper_harm[:-1] = beta.ppf(1 - ALPHA / 2, k + 1, n - k)
    return lower_benefit, upper_harm


def feasible(baseline: float, discordance: float, delta: float) -> bool:
    harm = (discordance - delta) / 2
    benefit = (discordance + delta) / 2
    both_correct = baseline - harm
    both_wrong = 1 - baseline - benefit
    return min(harm, benefit, both_correct, both_wrong) >= -1e-12


def simulate(n: int, discordance: float, delta: float) -> dict:
    harm = (discordance - delta) / 2
    benefit = (discordance + delta) / 2
    other = 1 - discordance
    draws = np.random.default_rng(seed(n, discordance, delta)).multinomial(
        n, [harm, benefit, other], size=REPLICATES
    )
    lower_benefit, upper_harm = interval_tables(n)
    bounds = lower_benefit[draws[:, 1]] - upper_harm[draws[:, 0]]
    passed = bounds > MARGIN
    count = int(passed.sum())
    estimate = count / REPLICATES
    z = norm.ppf(0.995)
    denominator = 1 + z * z / REPLICATES
    center = estimate + z * z / (2 * REPLICATES)
    spread = z * math.sqrt(estimate * (1 - estimate) / REPLICATES + z * z / (4 * REPLICATES * REPLICATES))
    return {
        "n": n,
        "paired_total_discordance": discordance,
        "true_delta_C": delta,
        "replicates": REPLICATES,
        "pass_count": count,
        "pass_probability": estimate,
        "wilson_99pct_lower": (center - spread) / denominator,
    }


def main() -> None:
    coarse_search = []
    upper = None
    for n in range(24, MAX_N + 1, 24):
        rows = [simulate(n, q, 0.0) for q in DISCORDANCE_GRID]
        minimum = min(row["wilson_99pct_lower"] for row in rows)
        coarse_search.append({"n": n, "minimum_wilson_99pct_lower_power": minimum, "by_discordance": rows})
        if minimum >= TARGET_POWER:
            upper = n
            break
    if upper is None:
        raise RuntimeError("CORRECTNESS_N_NOT_FOUND")
    lower = max(2, upper - 23)
    refinement_search = []
    selected = None
    for n in range(lower, upper + 1):
        rows = [simulate(n, q, 0.0) for q in DISCORDANCE_GRID]
        minimum = min(row["wilson_99pct_lower"] for row in rows)
        refinement_search.append({"n": n, "minimum_wilson_99pct_lower_power": minimum, "by_discordance": rows})
        if minimum >= TARGET_POWER:
            selected = n
            break
    if selected is None:
        raise RuntimeError("CORRECTNESS_REFINEMENT_N_NOT_FOUND")
    scenarios = []
    unique_runs = {}
    for baseline in BASELINE_GRID:
        for discordance in DISCORDANCE_GRID:
            for delta in DELTA_GRID:
                if not feasible(baseline, discordance, delta):
                    scenarios.append({"baseline_correctness": baseline, "paired_total_discordance": discordance, "true_delta_C": delta, "feasible": False})
                    continue
                key = (discordance, delta)
                if key not in unique_runs:
                    unique_runs[key] = simulate(selected, discordance, delta)
                scenarios.append({"baseline_correctness": baseline, "feasible": True, **unique_runs[key]})
    output = {
        "schema": "alva.eco-00.power-correctness-ni.v1",
        "status": "PASS",
        "method": "Bonferroni-conservative paired-trinomial risk-difference lower bound from exact Clopper-Pearson component bounds",
        "method_detail": "lower_97.5pct(benefit/n) minus upper_97.5pct(harm/n); simultaneous coverage is at least 95%",
        "alpha_one_sided": ALPHA,
        "noninferiority_margin": MARGIN,
        "target_power": TARGET_POWER,
        "planning_true_delta_C": 0.0,
        "selection_rule": "first use a 24-pair coarse bracket, then select the smallest integer in the final bracket whose minimum 99% Wilson lower confidence bound on simulated pass probability is at least 0.90 over the discordance grid",
        "replicates_per_scenario": REPLICATES,
        "deterministic_seed_domain": SEED_DOMAIN,
        "baseline_correctness_grid": BASELINE_GRID,
        "paired_total_discordance_grid": DISCORDANCE_GRID,
        "true_delta_C_grid": DELTA_GRID,
        "N_correctness_NI": selected,
        "coarse_search": coarse_search,
        "refinement_search": refinement_search,
        "full_nuisance_grid_at_selected_n": scenarios,
        "provider_generation_calls": 0,
        "input_token_calls": 0,
    }
    (HERE / "POWER-CORRECTNESS-NI.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
