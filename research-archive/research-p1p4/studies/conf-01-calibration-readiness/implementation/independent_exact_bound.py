"""Independent dense-lattice lower check for CONF exact nuisance optimization."""

from __future__ import annotations

import math


def _states(n: int):
    for minus in range(n + 1):
        for zero in range(n - minus + 1):
            plus = n - minus - zero
            yield (minus, zero, plus), plus - minus


def _mass(counts, probs):
    coefficient = math.factorial(sum(counts))
    for count in counts:
        coefficient //= math.factorial(count)
    answer = float(coefficient)
    for count, probability in zip(counts, probs):
        answer *= probability ** count
    return answer


def dense_grid_supremum(n_c: int, n_b: int, threshold: float, delta: float, denominator: int = 10) -> float:
    simplex = []
    for minus_i in range(denominator + 1):
        for plus_i in range(denominator - minus_i + 1):
            minus, plus = minus_i / denominator, plus_i / denominator
            simplex.append((minus, 1 - minus - plus, plus))
    best = 0.0
    for pc in simplex:
        for pb in simplex:
            if (pc[2] - pc[0]) - (pb[2] - pb[0]) > delta + 1e-15:
                continue
            value = 0.0
            for counts_c, score_c in _states(n_c):
                mass_c = _mass(counts_c, pc)
                for counts_b, score_b in _states(n_b):
                    if score_c / n_c - score_b / n_b + 1e-15 >= threshold:
                        value += mass_c * _mass(counts_b, pb)
            best = max(best, value)
    return best
