from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import norm, t


HERE = Path(__file__).resolve().parent
SEED_DOMAIN = "ALVA-ECO-00-PRIMARY-ANALYSIS-V1"
REPLICATES = 200_000
ALPHA = 0.05
MC_TOLERANCE = 0.0025
CALIBRATED_CRITICAL = float(norm.ppf(0.99))


HOMOGENEOUS = {
    "high_ties": ([-1, 1, 3], [0.10, 0.80, 0.10]),
    "zero_inflated": ([0, 4], [0.75, 0.25]),
    "right_skew": ([0, 1, 9], [0.50, 0.4375, 0.0625]),
    "left_skew": ([-7, 1, 2], [0.0625, 0.4375, 0.50]),
    "bounded_extremes": ([-22, 1, 24], [0.10, 0.80, 0.10]),
}


def seed(*parts: object) -> int:
    text = "|".join([SEED_DOMAIN, *(str(part) for part in parts)])
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def t_reject(sum_x: np.ndarray, sum_sq: np.ndarray, n: int, critical: float) -> np.ndarray:
    mean = sum_x / n
    variance = np.maximum((sum_sq - n * mean * mean) / (n - 1), 0.0)
    statistic = np.divide(mean - 1.0, np.sqrt(variance / n), out=np.full_like(mean, -np.inf), where=variance > 0)
    statistic[(variance == 0) & (mean > 1.0)] = np.inf
    return statistic > critical


def homogeneous(name: str, n: int, critical: float) -> tuple[int, float]:
    values, probabilities = HOMOGENEOUS[name]
    values = np.asarray(values, dtype=float)
    draws = np.random.default_rng(seed(name, n)).multinomial(n, probabilities, size=REPLICATES)
    total = draws @ values
    total_sq = draws @ (values * values)
    rejected = t_reject(total, total_sq, n, critical)
    return int(rejected.sum()), float(rejected.mean())


def heterogeneous(name: str, cell_means: list[int], n: int, critical: float) -> tuple[int, float]:
    if n % len(cell_means):
        raise ValueError("N_NOT_BALANCED_FOR_HETEROGENEOUS_SCENARIO")
    per_cell = n // len(cell_means)
    total = np.zeros(REPLICATES)
    total_sq = np.zeros(REPLICATES)
    rng = np.random.default_rng(seed(name, n))
    for mean in cell_means:
        values = np.asarray([mean - 1, mean, mean + 1], dtype=float)
        draws = rng.multinomial(per_cell, [0.25, 0.50, 0.25], size=REPLICATES)
        total += draws @ values
        total_sq += draws @ (values * values)
    rejected = t_reject(total, total_sq, n, critical)
    return int(rejected.sum()), float(rejected.mean())


def wilson_upper(events: int, total: int, confidence: float = 0.99) -> float:
    z = norm.ppf(confidence)
    p = events / total
    denominator = 1 + z * z / total
    center = p + z * z / (2 * total)
    spread = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return (center + spread) / denominator


def main() -> None:
    scenarios = []
    nominal_scenarios = []
    for n in [96, 1824]:
        for name in HOMOGENEOUS:
            events, rate = homogeneous(name, n, CALIBRATED_CRITICAL)
            scenarios.append({
                "scenario": name,
                "n": n,
                "mean_under_null": 1.0,
                "rejections": events,
                "replicates": REPLICATES,
                "type_I_error": rate,
                "wilson_99pct_upper": wilson_upper(events, REPLICATES),
            })
            nominal_events, nominal_rate = homogeneous(name, n, float(t.ppf(1 - ALPHA, n - 1)))
            nominal_scenarios.append({"scenario": name, "n": n, "type_I_error": nominal_rate, "rejections": nominal_events})
        regime_means = [-1, 0, 2, 3]
        events, rate = heterogeneous("regime_mixture", regime_means, n, CALIBRATED_CRITICAL)
        scenarios.append({"scenario": "regime_mixture", "n": n, "mean_under_null": 1.0, "rejections": events, "replicates": REPLICATES, "type_I_error": rate, "wilson_99pct_upper": wilson_upper(events, REPLICATES)})
        nominal_events, nominal_rate = heterogeneous("regime_mixture", regime_means, n, float(t.ppf(1 - ALPHA, n - 1)))
        nominal_scenarios.append({"scenario": "regime_mixture", "n": n, "type_I_error": nominal_rate, "rejections": nominal_events})
        archetype_means = [-2, -1, 0, 2, 3, 4]
        events, rate = heterogeneous("archetype_mixture", archetype_means, n, CALIBRATED_CRITICAL)
        scenarios.append({"scenario": "archetype_mixture", "n": n, "mean_under_null": 1.0, "rejections": events, "replicates": REPLICATES, "type_I_error": rate, "wilson_99pct_upper": wilson_upper(events, REPLICATES)})
        nominal_events, nominal_rate = heterogeneous("archetype_mixture", archetype_means, n, float(t.ppf(1 - ALPHA, n - 1)))
        nominal_scenarios.append({"scenario": "archetype_mixture", "n": n, "type_I_error": nominal_rate, "rejections": nominal_events})
        combined_means = [-2] * 3 + [-1] * 3 + [0] * 3 + [1] * 6 + [2] * 3 + [3] * 3 + [4] * 3
        events, rate = heterogeneous("balanced_24_cell_mixture", combined_means, n, CALIBRATED_CRITICAL)
        scenarios.append({"scenario": "balanced_24_cell_mixture", "n": n, "mean_under_null": 1.0, "rejections": events, "replicates": REPLICATES, "type_I_error": rate, "wilson_99pct_upper": wilson_upper(events, REPLICATES)})
        nominal_events, nominal_rate = heterogeneous("balanced_24_cell_mixture", combined_means, n, float(t.ppf(1 - ALPHA, n - 1)))
        nominal_scenarios.append({"scenario": "balanced_24_cell_mixture", "n": n, "type_I_error": nominal_rate, "rejections": nominal_events})
    maximum = max(row["type_I_error"] for row in scenarios)
    nominal_maximum = max(row["type_I_error"] for row in nominal_scenarios)
    output = {
        "schema": "alva.eco-00.primary-analysis-validation.v1",
        "status": "PASS" if maximum <= ALPHA + MC_TOLERANCE else "FAIL",
        "selected_method": "SIMULATION_CALIBRATED_STUDENTIZED_PAIRED_MEAN_DIFFERENCE",
        "test_null_boundary": 1.0,
        "alpha": ALPHA,
        "confidence_bound": "simulation-calibrated one-sided lower bound with at least 95% coverage over the frozen nuisance grid",
        "calibrated_critical_value": CALIBRATED_CRITICAL,
        "calibration_rule": "fixed 0.99 standard-normal critical value selected before inspecting ECO-01 outcomes after the nominal Student-t procedure failed the frozen skew scenario",
        "bounded_support": [-24, 24],
        "replicates_per_scenario": REPLICATES,
        "deterministic_seed_domain": SEED_DOMAIN,
        "monte_carlo_tolerance": MC_TOLERANCE,
        "pass_rule": "maximum empirical type-I error <= 0.0525",
        "maximum_empirical_type_I_error": maximum,
        "rejected_candidate": {
            "method": "NOMINAL_ONE_SIDED_PAIRED_STUDENT_T",
            "status": "REJECTED",
            "maximum_empirical_type_I_error": nominal_maximum,
            "reason": "Exceeded alpha plus Monte Carlo tolerance under the frozen nuisance grid.",
            "scenarios": nominal_scenarios
        },
        "scenarios": scenarios,
        "provider_generation_calls": 0,
        "input_token_calls": 0,
    }
    (HERE / "PRIMARY-ANALYSIS-VALIDATION.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    if output["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
