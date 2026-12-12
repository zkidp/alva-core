"""Frozen post-calibration power/sensitivity machinery; not executed in CONF-01."""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from statistics import NormalDist
from typing import Iterable

BALANCED_N_GRID = tuple(range(24, 161, 8))
MONTE_CARLO_STUDIES_PER_SCENARIO = 100_000
MONTE_CARLO_MAX_95_HALF_WIDTH = 0.005
ALPHA = 0.05
POWER_MINIMUM = 0.80
DELTA_CANDIDATES = (0.10, 0.15, 0.20)
FORMAL_SESSION_CEILING = 960
REQUESTS_PER_SESSION_CEILING = 12
FORMAL_PROVIDER_REQUEST_CEILING = FORMAL_SESSION_CEILING * REQUESTS_PER_SESSION_CEILING
TYPE_I_TRINOMIAL_GRID_STEP = 0.10
RNG_ALGORITHM = "SHA256_COUNTER_U64_V1"
RNG_SEED = "CONF-POWER-V1|b6da3be7f053314b1fd3a21e6f46791e76432eee"


class CounterRNG:
    def __init__(self, seed: str):
        self.seed = seed.encode("utf-8")
        self.counter = 0

    def random(self) -> float:
        block = hashlib.sha256(self.seed + b"\n" + self.counter.to_bytes(16, "big")).digest()
        self.counter += 1
        return int.from_bytes(block[:8], "big") / 2**64


def draw_trinomial(rng: CounterRNG, probabilities: tuple[float, float, float]) -> int:
    if min(probabilities) < 0 or abs(sum(probabilities) - 1) > 1e-12:
        raise ValueError("invalid trinomial probabilities")
    u = rng.random()
    if u < probabilities[0]:
        return -1
    if u < probabilities[0] + probabilities[1]:
        return 0
    return 1


def simultaneous_wilson_intervals(counts: Iterable[int], alpha: float = 0.05) -> list[tuple[float, float]]:
    """Bonferroni-Wilson intervals for multinomial cell sensitivity bounds."""
    counts = list(counts)
    n, k = sum(counts), len(counts)
    if n <= 0 or k <= 0:
        raise ValueError("non-empty counts required")
    z = NormalDist().inv_cdf(1 - alpha / (2 * k))
    intervals = []
    for count in counts:
        p = count / n
        denominator = 1 + z * z / n
        center = (p + z * z / (2 * n)) / denominator
        radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
        intervals.append((max(0.0, center - radius), min(1.0, center + radius)))
    return intervals


def attrition_reserve(required_tasks: int, rejected: int, generated: int) -> int:
    """Prospective reserve from a one-sided 95% Wilson upper rejection rate.

    A floor of 10% protects against sparse zero-rejection calibration; a rate
    above 30% is a HOLD rather than an expanding reserve.
    """
    if generated <= 0 or not 0 <= rejected <= generated:
        raise ValueError("invalid qualification counts")
    z = NormalDist().inv_cdf(0.95)
    p = rejected / generated
    denominator = 1 + z * z / generated
    center = (p + z * z / (2 * generated)) / denominator
    radius = z * math.sqrt(p * (1 - p) / generated + z * z / (4 * generated * generated)) / denominator
    upper = min(1.0, center + radius)
    reserve_rate = max(0.10, upper)
    if reserve_rate > 0.30:
        raise RuntimeError("HOLD_CONF_QUALIFICATION_ATTRITION_ABOVE_CAP")
    return math.ceil(required_tasks * reserve_rate / (1 - reserve_rate))


def leave_one_template_family_out(records: list[dict]) -> list[dict]:
    families = sorted({record["family"] for record in records})
    return [
        {"excluded_family": family, "records": [r for r in records if r["family"] != family]}
        for family in families
    ]


def trinomial_parameter_grid(step: float = TYPE_I_TRINOMIAL_GRID_STEP) -> list[tuple[float, float, float]]:
    denominator = round(1 / step)
    if denominator <= 0 or abs(denominator * step - 1) > 1e-12:
        raise ValueError("step must exactly divide one")
    return [
        (minus / denominator, zero / denominator, plus / denominator)
        for minus in range(denominator + 1)
        for zero in range(denominator - minus + 1)
        for plus in (denominator - minus - zero,)
    ]


def exact_critical_interaction(
    n_c: int,
    n_b: int,
    delta: float,
    *,
    alpha: float = ALPHA,
    optimizer_tolerance: float = 0.001,
) -> tuple[float | None, list[dict]]:
    """Build the exact-test rejection boundary before Monte Carlo power.

    The exact p-value depends on n_C, n_B and the observed interaction, so one
    representative count pair is sufficient for each attainable statistic.
    """
    from exact_interaction_test import exact_unconditional_pvalue, statistic

    representatives = {}
    for score_c in range(-n_c, n_c + 1):
        counts_c = (max(-score_c, 0), n_c - abs(score_c), max(score_c, 0))
        for score_b in range(-n_b, n_b + 1):
            counts_b = (max(-score_b, 0), n_b - abs(score_b), max(score_b, 0))
            value = statistic(counts_c, counts_b)
            representatives.setdefault(round(value, 15), (counts_c, counts_b))
    audit = []
    rejected_values = []
    for value in sorted(representatives, reverse=True):
        counts_c, counts_b = representatives[value]
        result = exact_unconditional_pvalue(
            counts_c, counts_b, delta, tolerance=optimizer_tolerance,
        )
        audit.append({
            "interaction": value, "p_value_upper": result.p_value_upper,
            "optimizer_gap": result.optimizer_gap, "converged": result.converged,
        })
        if result.converged and result.p_value_upper <= alpha:
            rejected_values.append(value)
            continue
        # Exact upper-tail p-values are monotone as the observed threshold
        # decreases. Once the descending scan does not reject, no smaller
        # attainable statistic can enter the rejection region.
        break
    critical = min(rejected_values) if rejected_values else None
    return critical, audit


def simulate_power_at_critical(
    n_c: int,
    n_b: int,
    probabilities_c: tuple[float, float, float],
    probabilities_b: tuple[float, float, float],
    critical_interaction: float,
    *,
    studies: int = MONTE_CARLO_STUDIES_PER_SCENARIO,
    seed_suffix: str = "default",
) -> dict[str, float | int]:
    rng = CounterRNG(RNG_SEED + "|" + seed_suffix)
    rejected = 0
    for _ in range(studies):
        sum_c = sum(draw_trinomial(rng, probabilities_c) for _ in range(n_c))
        sum_b = sum(draw_trinomial(rng, probabilities_b) for _ in range(n_b))
        rejected += (sum_c / n_c - sum_b / n_b) + 1e-15 >= critical_interaction
    estimate = rejected / studies
    half_width = 1.96 * math.sqrt(estimate * (1 - estimate) / studies)
    return {"studies": studies, "rejected": rejected, "estimate": estimate, "wald_95_half_width": half_width}


@dataclass(frozen=True)
class FrozenPowerConfiguration:
    balanced_n_grid: tuple[int, ...] = BALANCED_N_GRID
    monte_carlo_studies: int = MONTE_CARLO_STUDIES_PER_SCENARIO
    alpha: float = ALPHA
    power_minimum: float = POWER_MINIMUM
    delta_candidates: tuple[float, ...] = DELTA_CANDIDATES
    type_i_grid_step: float = TYPE_I_TRINOMIAL_GRID_STEP
    formal_session_ceiling: int = FORMAL_SESSION_CEILING
    formal_provider_request_ceiling: int = FORMAL_PROVIDER_REQUEST_CEILING
    rng_algorithm: str = RNG_ALGORITHM
    rng_seed: str = RNG_SEED


def validate_configuration() -> dict[str, bool]:
    max_half_width = 1.96 * math.sqrt(0.25 / MONTE_CARLO_STUDIES_PER_SCENARIO)
    return {
        "balanced_grid_strictly_increasing": all(a < b for a, b in zip(BALANCED_N_GRID, BALANCED_N_GRID[1:])),
        "balanced_grid_fits_session_ceiling": max(BALANCED_N_GRID) * 2 * 3 <= FORMAL_SESSION_CEILING,
        "monte_carlo_precision_met": max_half_width <= MONTE_CARLO_MAX_95_HALF_WIDTH,
        "candidate_delta_set_preserved": DELTA_CANDIDATES == (0.10, 0.15, 0.20),
        "alpha_exact": ALPHA == 0.05,
        "power_minimum_exact": POWER_MINIMUM == 0.80,
        "request_ceiling_consistent": FORMAL_PROVIDER_REQUEST_CEILING == FORMAL_SESSION_CEILING * REQUESTS_PER_SESSION_CEILING,
        "type_i_grid_has_66_simplex_points": len(trinomial_parameter_grid()) == 66,
    }
