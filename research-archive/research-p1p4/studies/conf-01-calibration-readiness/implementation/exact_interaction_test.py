"""Conservative exact-unconditional test for two trinomial paired-difference samples.

The finite sampling support is enumerated exactly. Nuisance maximization uses a
deterministic branch-and-bound. Each box's upper bound follows from the total-
variation bound between categorical product measures, so the returned p-value
uses the proven upper bound and cannot be anti-conservative within tolerance.
"""

from __future__ import annotations

import heapq
import itertools
import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable


def count_states(n: int) -> Iterable[tuple[int, int, int]]:
    for minus in range(n + 1):
        for plus in range(n - minus + 1):
            yield minus, n - minus - plus, plus


def multinomial_probability(counts: tuple[int, int, int], probs: tuple[float, float, float]) -> float:
    n = sum(counts)
    coefficient = math.factorial(n)
    for count in counts:
        coefficient //= math.factorial(count)
    value = float(coefficient)
    for count, prob in zip(counts, probs):
        value *= prob ** count
    return value


@lru_cache(maxsize=None)
def support(n: int) -> tuple[tuple[tuple[int, int, int], int], ...]:
    return tuple((counts, counts[2] - counts[0]) for counts in count_states(n))


def tail_probability(
    n_c: int,
    n_b: int,
    threshold: float,
    probs_c: tuple[float, float, float],
    probs_b: tuple[float, float, float],
) -> float:
    total = 0.0
    dist_c = [(score, multinomial_probability(counts, probs_c)) for counts, score in support(n_c)]
    dist_b = [(score, multinomial_probability(counts, probs_b)) for counts, score in support(n_b)]
    for score_c, probability_c in dist_c:
        for score_b, probability_b in dist_b:
            if score_c / n_c - score_b / n_b + 1e-15 >= threshold:
                total += probability_c * probability_b
    return min(1.0, max(0.0, total))


def statistic(counts_c: tuple[int, int, int], counts_b: tuple[int, int, int]) -> float:
    n_c, n_b = sum(counts_c), sum(counts_b)
    return (counts_c[2] - counts_c[0]) / n_c - (counts_b[2] - counts_b[0]) / n_b


Box = tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]


def _simplex_feasible(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return a[0] >= 0 and b[0] >= 0 and a[0] + b[0] <= 1 + 1e-15


def _null_feasible(box: Box, delta: float) -> bool:
    cm, cp, bm, bp = box
    if not _simplex_feasible(cm, cp) or not _simplex_feasible(bm, bp):
        return False
    minimum_interaction = (cp[0] - cm[1]) - (bp[1] - bm[0])
    return minimum_interaction <= delta + 1e-15


def _project_simplex(minus: float, plus: float) -> tuple[float, float, float]:
    minus, plus = max(0.0, minus), max(0.0, plus)
    if minus + plus > 1:
        scale = 1 / (minus + plus)
        minus, plus = minus * scale, plus * scale
    return minus, 1 - minus - plus, plus


def _candidate_points(box: Box, delta: float) -> list[tuple[tuple[float, float, float], tuple[float, float, float]]]:
    values = [[lo, (lo + hi) / 2, hi] for lo, hi in box]
    points = []
    for cm, cp, bm, bp in itertools.product(*values):
        pc = _project_simplex(cm, cp)
        pb = _project_simplex(bm, bp)
        if pc[2] - pc[0] - (pb[2] - pb[0]) <= delta + 1e-12:
            points.append((pc, pb))
    # A deterministic null-boundary projection improves the incumbent.
    pc = _project_simplex((box[0][0] + box[0][1]) / 2, (box[1][0] + box[1][1]) / 2)
    pb = _project_simplex((box[2][0] + box[2][1]) / 2, (box[3][0] + box[3][1]) / 2)
    excess = (pc[2] - pc[0]) - (pb[2] - pb[0]) - delta
    if excess > 0:
        # Shift C toward zero/negative and B toward zero/positive symmetrically.
        shift = excess / 4
        pc = _project_simplex(pc[0] + shift, pc[2] - shift)
        pb = _project_simplex(pb[0] - shift, pb[2] + shift)
    if (pc[2] - pc[0]) - (pb[2] - pb[0]) <= delta + 1e-10:
        points.append((pc, pb))
    return points


def _parameter_bounds(box: Box, probs: tuple[float, float, float], offset: int) -> float:
    minus_box, plus_box = box[offset], box[offset + 1]
    zero_lo = max(0.0, 1 - minus_box[1] - plus_box[1])
    zero_hi = min(1.0, 1 - minus_box[0] - plus_box[0])
    return (
        max(abs(probs[0] - minus_box[0]), abs(probs[0] - minus_box[1]))
        + max(abs(probs[1] - zero_lo), abs(probs[1] - zero_hi))
        + max(abs(probs[2] - plus_box[0]), abs(probs[2] - plus_box[1]))
    )


def _box_bounds(box: Box, n_c: int, n_b: int, threshold: float, delta: float) -> tuple[float, float]:
    points = _candidate_points(box, delta)
    if not points:
        return 0.0, 0.0
    lower, upper = 0.0, 1.0
    local_uppers = []
    for pc, pb in points:
        value = tail_probability(n_c, n_b, threshold, pc, pb)
        lower = max(lower, value)
        # TV(P^n,Q^n) <= n * TV(P,Q); event-probability difference <= TV.
        radius = 0.5 * n_c * _parameter_bounds(box, pc, 0)
        radius += 0.5 * n_b * _parameter_bounds(box, pb, 2)
        local_uppers.append(min(1.0, value + radius))
    # A second independent upper bound evaluates the tail polynomial with
    # interval maxima for every non-negative multinomial term. Dependency is
    # deliberately ignored, making this conservative; subdivision tightens it.
    arm_uppers = []
    for n, offset in ((n_c, 0), (n_b, 2)):
        minus_box, plus_box = box[offset], box[offset + 1]
        categorical_hi = (
            minus_box[1],
            min(1.0, 1 - minus_box[0] - plus_box[0]),
            plus_box[1],
        )
        state_upper = []
        for counts, score in support(n):
            state_upper.append((score, min(1.0, multinomial_probability(counts, categorical_hi))))
        arm_uppers.append(state_upper)
    polynomial_upper = 0.0
    for score_c, probability_c in arm_uppers[0]:
        for score_b, probability_b in arm_uppers[1]:
            if score_c / n_c - score_b / n_b + 1e-15 >= threshold:
                polynomial_upper += probability_c * probability_b
    upper = min(min(local_uppers), min(1.0, polynomial_upper))
    return lower, max(lower, upper)


@dataclass(frozen=True)
class ExactResult:
    p_value_upper: float
    supremum_lower: float
    optimizer_gap: float
    boxes_evaluated: int
    converged: bool


def exact_unconditional_pvalue(
    counts_c: tuple[int, int, int],
    counts_b: tuple[int, int, int],
    delta: float,
    *,
    tolerance: float = 0.01,
    max_boxes: int = 200_000,
) -> ExactResult:
    n_c, n_b = sum(counts_c), sum(counts_b)
    if n_c <= 0 or n_b <= 0:
        raise ValueError("both strata require at least one task")
    threshold = statistic(counts_c, counts_b)
    root: Box = ((0.0, 1.0),) * 4  # type: ignore[assignment]
    lower, upper = _box_bounds(root, n_c, n_b, threshold, delta)
    heap: list[tuple[float, int, Box, float]] = [(-upper, 0, root, lower)]
    global_lower = lower
    evaluated = 1
    serial = 0

    while heap and evaluated < max_boxes:
        global_upper = -heap[0][0]
        if global_upper - global_lower <= tolerance:
            break
        _, _, box, _ = heapq.heappop(heap)
        widths = [hi - lo for lo, hi in box]
        split = max(range(4), key=lambda i: (widths[i], -i))
        lo, hi = box[split]
        mid = (lo + hi) / 2
        for interval in ((lo, mid), (mid, hi)):
            child_list = list(box)
            child_list[split] = interval
            child = tuple(child_list)  # type: ignore[assignment]
            if not _null_feasible(child, delta):
                continue
            child_lower, child_upper = _box_bounds(child, n_c, n_b, threshold, delta)
            evaluated += 1
            global_lower = max(global_lower, child_lower)
            serial += 1
            heapq.heappush(heap, (-child_upper, serial, child, child_lower))
    global_upper = max(global_lower, -heap[0][0] if heap else global_lower)
    return ExactResult(
        p_value_upper=min(1.0, global_upper),
        supremum_lower=global_lower,
        optimizer_gap=max(0.0, global_upper - global_lower),
        boxes_evaluated=evaluated,
        converged=global_upper - global_lower <= tolerance,
    )


def lower_confidence_bound(
    counts_c: tuple[int, int, int],
    counts_b: tuple[int, int, int],
    *,
    alpha: float = 0.05,
    p_tolerance: float = 0.01,
    delta_tolerance: float = 0.01,
) -> float:
    lo, hi = -2.0, 2.0
    for _ in range(math.ceil(math.log2((hi - lo) / delta_tolerance))):
        mid = (lo + hi) / 2
        result = exact_unconditional_pvalue(
            counts_c, counts_b, mid, tolerance=p_tolerance,
        )
        if result.p_value_upper <= alpha:
            lo = mid
        else:
            hi = mid
    return lo
