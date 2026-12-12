#!/usr/bin/env python3
"""E5 design operating-characteristic simulator.

This module implements POWER-SIMULATION-SPEC.md Revision 4.  The executable
has a fail-closed boundary: reduced synthetic smoke runs are allowed, while the
full frozen grid requires a separate authorization record that does not exist at
implementation time.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


FAMILIES = ("set_effect", "rename_entity", "migrate_signature")
HETEROGENEITY = {
    "low": (0.35, 0.15),
    "e4_like": (0.90, 0.50),
    "high": (1.40, 0.90),
}
MASTER_ENTROPY = 20260830
CALIBRATION_ENTROPY = 20260831
CALIBRATION_TOLERANCE = 0.001
FULL_AUTHORIZATION = "E5_POWER_SIMULATION_AUTHORIZED"
AUTHORIZATION_BINDING_HOLD = "HOLD_E5_POWER_AUTHORIZATION_BINDING_MISMATCH"
SCRIPT_PATH = Path(__file__).resolve()
SIMULATION_DIR = SCRIPT_PATH.parent
EXPERIMENT_DIR = SIMULATION_DIR.parent
POWER_SPEC_PATH = EXPERIMENT_DIR / "POWER-SIMULATION-SPEC.md"
PREREGISTRATION_PATH = EXPERIMENT_DIR / "E5-PREREGISTRATION-DRAFT.md"
ENVIRONMENT_LOCK_PATH = SIMULATION_DIR / "ENVIRONMENT-LOCK.json"
BINDING_FIELDS = (
    "phase",
    "script_sha256",
    "config_sha256",
    "power_spec_sha256",
    "preregistration_sha256",
    "environment_lock_sha256",
    "expected_scenario_count",
    "expected_studies_per_scenario",
    "expected_calibration_size",
    "environment",
)


class SimulationError(RuntimeError):
    """Base class for fail-closed simulation errors."""


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _current_environment() -> dict[str, str]:
    return {
        "byteorder": sys.byteorder,
        "machine": platform.machine(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "python": sys.version,
        "python_implementation": platform.python_implementation(),
    }


def _binding_hold(reasons: Sequence[str]) -> SimulationError:
    return SimulationError(f"{AUTHORIZATION_BINDING_HOLD}: " + "; ".join(reasons))


class InfeasibleCalibration(SimulationError):
    def __init__(
        self,
        group: str,
        target: float,
        attainable_min: float,
        attainable_max: float,
    ) -> None:
        self.group = group
        self.target = target
        self.attainable_min = attainable_min
        self.attainable_max = attainable_max
        super().__init__(
            f"{group}: requested marginal delta {target:.6f} outside "
            f"[{attainable_min:.6f}, {attainable_max:.6f}]"
        )


@dataclass(frozen=True)
class EffectGroup:
    name: str
    family: str
    count: int
    target_delta: float

    def validate(self) -> None:
        if self.count <= 0:
            raise ValueError(f"group {self.name!r} has non-positive count")
        if self.family not in FAMILIES and self.family != "neutral":
            raise ValueError(f"unknown family {self.family!r}")
        if not -1.0 <= self.target_delta <= 1.0:
            raise ValueError(f"invalid marginal delta {self.target_delta}")


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    kind: str
    baseline: float
    heterogeneity: str
    groups: tuple[EffectGroup, ...]
    studies: int
    replicates: int = 3
    rho: float = 0.0
    sharp_null: bool = False
    classification: str = "engineering"

    def validate(self) -> None:
        if self.kind not in {"applicable", "neutral", "size"}:
            raise ValueError(f"unknown kind {self.kind!r}")
        if not 0.0 < self.baseline < 1.0:
            raise ValueError("baseline must be inside (0, 1)")
        if self.heterogeneity not in HETEROGENEITY:
            raise ValueError(f"unknown heterogeneity {self.heterogeneity!r}")
        if self.studies <= 0 or self.replicates <= 0:
            raise ValueError("studies and replicates must be positive")
        if not 0.0 <= self.rho < 1.0:
            raise ValueError("rho must be in [0, 1)")
        if not self.groups:
            raise ValueError("at least one effect group is required")
        names = [group.name for group in self.groups]
        if len(names) != len(set(names)):
            raise ValueError("effect-group names must be unique within a scenario")
        for group in self.groups:
            group.validate()
        if self.sharp_null and any(abs(g.target_delta) > 1e-12 for g in self.groups):
            raise ValueError("sharp-null groups must all target zero")

    def canonical_dict(self) -> dict[str, Any]:
        return {
            "baseline": self.baseline,
            "classification": self.classification,
            "groups": [asdict(g) for g in self.groups],
            "heterogeneity": self.heterogeneity,
            "kind": self.kind,
            "replicates": self.replicates,
            "rho": self.rho,
            "scenario_id": self.scenario_id,
            "sharp_null": self.sharp_null,
            "studies": self.studies,
        }

    def canonical_json(self) -> str:
        return json.dumps(
            self.canonical_dict(), sort_keys=True, separators=(",", ":")
        )


@dataclass(frozen=True)
class Calibration:
    group: str
    shift: float
    target_delta: float
    realized_delta: float
    attainable_min: float
    attainable_max: float


def logistic(x: np.ndarray | float) -> np.ndarray:
    values = np.asarray(x, dtype=np.float64)
    out = np.empty_like(values)
    pos = values >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-values[pos]))
    exp_x = np.exp(values[~pos])
    out[~pos] = exp_x / (1.0 + exp_x)
    return out


def logit(p: np.ndarray | float) -> np.ndarray:
    values = np.asarray(p, dtype=np.float64)
    clipped = np.clip(values, 1e-12, 1.0 - 1e-12)
    return np.log(clipped / (1.0 - clipped))


def wilson_interval(
    successes: int, total: int, z: float = 1.959963984540054
) -> tuple[float, float]:
    if total <= 0:
        raise ValueError("total must be positive")
    if not 0 <= successes <= total:
        raise ValueError("successes must be within [0,total]")
    phat = successes / total
    denom = 1.0 + z * z / total
    centre = (phat + z * z / (2.0 * total)) / denom
    radius = (
        z
        * math.sqrt(phat * (1.0 - phat) / total + z * z / (4.0 * total * total))
        / denom
    )
    return max(0.0, centre - radius), min(1.0, centre + radius)


def exact_sign_flip_pvalue(scaled_deltas: Sequence[int]) -> float:
    """Exact upper-tail sign-flip p-value for deltas multiplied by replicates."""
    observed = int(sum(scaled_deltas))
    magnitudes = [abs(int(value)) for value in scaled_deltas if int(value) != 0]
    if not magnitudes:
        return 1.0
    counts = tuple(magnitudes.count(value) for value in (1, 2, 3))
    return _exact_pvalue_from_signature(*counts, observed)


@lru_cache(maxsize=250_000)
def _exact_pvalue_from_signature(n1: int, n2: int, n3: int, observed: int) -> float:
    magnitudes = [1] * n1 + [2] * n2 + [3] * n3
    distribution: dict[int, int] = {0: 1}
    for magnitude in magnitudes:
        nxt: dict[int, int] = defaultdict(int)
        for partial, count in distribution.items():
            nxt[partial + magnitude] += count
            nxt[partial - magnitude] += count
        distribution = dict(nxt)
    upper = sum(count for value, count in distribution.items() if value >= observed)
    return upper / (2 ** len(magnitudes))


def exact_sign_flip_pvalues(scaled_matrix: np.ndarray) -> np.ndarray:
    """Batch exact p-values, deduplicated by sufficient sign-flip signature."""
    values = np.asarray(scaled_matrix, dtype=np.int16)
    if values.ndim != 2:
        raise ValueError("scaled_matrix must be two-dimensional")
    absolute = np.abs(values)
    signatures = np.column_stack(
        [
            np.count_nonzero(absolute == magnitude, axis=1)
            for magnitude in (1, 2, 3)
        ]
        + [np.sum(values, axis=1)]
    ).astype(np.int16)
    unique, inverse = np.unique(signatures, axis=0, return_inverse=True)
    unique_p = np.array(
        [
            _exact_pvalue_from_signature(
                int(signature[0]),
                int(signature[1]),
                int(signature[2]),
                int(signature[3]),
            )
            for signature in unique
        ],
        dtype=np.float64,
    )
    return unique_p[inverse]


def brute_force_sign_flip_pvalue(scaled_deltas: Sequence[int]) -> float:
    observed = int(sum(scaled_deltas))
    magnitudes = [abs(int(value)) for value in scaled_deltas if int(value) != 0]
    if not magnitudes:
        return 1.0
    upper = 0
    total = 1 << len(magnitudes)
    for mask in range(total):
        value = sum(
            magnitude if mask & (1 << index) else -magnitude
            for index, magnitude in enumerate(magnitudes)
        )
        upper += value >= observed
    return upper / total


def _bisect_monotone(function: Any, target: float, low: float = -40.0, high: float = 40.0) -> float:
    f_low = float(function(low))
    f_high = float(function(high))
    if target < f_low - CALIBRATION_TOLERANCE or target > f_high + CALIBRATION_TOLERANCE:
        raise ValueError((f_low, f_high))
    for _ in range(100):
        mid = (low + high) / 2.0
        value = float(function(mid))
        if value < target:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def calibrate_baseline(
    baseline_noise: np.ndarray,
    family_offsets: np.ndarray,
    target: float,
) -> float:
    def marginal(alpha: float) -> float:
        return float(np.mean(logistic(alpha + family_offsets + baseline_noise)))

    try:
        alpha = _bisect_monotone(marginal, target)
    except ValueError as exc:
        raise SimulationError(f"baseline target {target} infeasible: {exc}") from exc
    realized = marginal(alpha)
    if abs(realized - target) > CALIBRATION_TOLERANCE:
        raise SimulationError(
            f"baseline calibration error {realized - target:+.6f} exceeds tolerance"
        )
    return alpha


def calibrate_effect_shift(
    group: str,
    p_text: np.ndarray,
    treatment_noise: np.ndarray,
    target_delta: float,
) -> Calibration:
    base_logits = logit(p_text)

    def marginal_delta(shift: float) -> float:
        return float(np.mean(logistic(base_logits + shift + treatment_noise) - p_text))

    attainable_min = marginal_delta(-40.0)
    attainable_max = marginal_delta(40.0)
    try:
        shift = _bisect_monotone(marginal_delta, target_delta)
    except ValueError as exc:
        low, high = exc.args[0]
        raise InfeasibleCalibration(group, target_delta, low, high) from exc
    realized = marginal_delta(shift)
    if abs(realized - target_delta) > CALIBRATION_TOLERANCE:
        raise SimulationError(
            f"{group}: calibration error {realized - target_delta:+.6f} exceeds tolerance"
        )
    return Calibration(
        group=group,
        shift=shift,
        target_delta=target_delta,
        realized_delta=realized,
        attainable_min=attainable_min,
        attainable_max=attainable_max,
    )


def beta_binomial_counts(
    rng: np.random.Generator,
    p: np.ndarray,
    replicates: int,
    rho: float,
) -> np.ndarray:
    if rho == 0.0:
        return rng.binomial(replicates, p)
    kappa = 1.0 / rho - 1.0
    values = np.asarray(p, dtype=np.float64)
    result = np.empty(values.shape, dtype=np.int16)
    low = values <= 0.0
    high = values >= 1.0
    middle = ~(low | high)
    result[low] = 0
    result[high] = replicates
    if np.any(middle):
        alpha = values[middle] * kappa
        beta = (1.0 - values[middle]) * kappa
        p_star = rng.beta(alpha, beta)
        result[middle] = rng.binomial(replicates, p_star)
    return result


def _scenario_entropy(scenario: Scenario, master: int) -> list[int]:
    digest = hashlib.sha256(scenario.canonical_json().encode("utf-8")).digest()
    words = np.frombuffer(digest, dtype=">u4").astype(np.uint32).tolist()
    return [master, *[int(word) for word in words]]


def _family_offset_map(rotation: int = 0) -> dict[str, float]:
    values = (-0.35, 0.0, 0.35)
    return {
        family: values[(index + rotation) % len(values)]
        for index, family in enumerate(FAMILIES)
    }


def _calibration_for_scenario(
    scenario: Scenario,
    calibration_size: int,
    family_offsets: Mapping[str, float],
) -> tuple[float, dict[str, Calibration]]:
    baseline_sd, treatment_sd = HETEROGENEITY[scenario.heterogeneity]
    rng = np.random.Generator(
        np.random.PCG64DXSM(
            np.random.SeedSequence(_scenario_entropy(scenario, CALIBRATION_ENTROPY))
        )
    )
    group_weights = np.array([group.count for group in scenario.groups], dtype=float)
    group_weights /= group_weights.sum()
    allocations = np.maximum(1, np.floor(group_weights * calibration_size).astype(int))
    while allocations.sum() < calibration_size:
        allocations[int(np.argmax(group_weights - allocations / calibration_size))] += 1
    while allocations.sum() > calibration_size:
        index = int(np.argmax(allocations))
        if allocations[index] > 1:
            allocations[index] -= 1

    baseline_chunks: list[np.ndarray] = []
    offset_chunks: list[np.ndarray] = []
    group_noise: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for group, count in zip(scenario.groups, allocations, strict=True):
        z_base = rng.normal(size=int(count))
        z_effect = rng.normal(size=int(count))
        base_noise = baseline_sd * z_base
        offset = np.full(int(count), family_offsets.get(group.family, 0.0))
        baseline_chunks.append(base_noise)
        offset_chunks.append(offset)
        group_noise[group.name] = (base_noise, treatment_sd * z_effect)

    alpha = calibrate_baseline(
        np.concatenate(baseline_chunks), np.concatenate(offset_chunks), scenario.baseline
    )
    calibrations: dict[str, Calibration] = {}
    for group in scenario.groups:
        base_noise, treatment_noise = group_noise[group.name]
        p_text = logistic(alpha + family_offsets.get(group.family, 0.0) + base_noise)
        if scenario.sharp_null:
            calibrations[group.name] = Calibration(
                group=group.name,
                shift=0.0,
                target_delta=0.0,
                realized_delta=0.0,
                attainable_min=-float(np.mean(p_text)),
                attainable_max=1.0 - float(np.mean(p_text)),
            )
        else:
            calibrations[group.name] = calibrate_effect_shift(
                group.name, p_text, treatment_noise, group.target_delta
            )
    return alpha, calibrations


def run_scenario(
    scenario: Scenario,
    *,
    calibration_size: int = 1_000_000,
    family_offset_rotation: int | None = None,
) -> dict[str, Any]:
    scenario.validate()
    offsets = (
        {family: 0.0 for family in FAMILIES}
        if family_offset_rotation is None
        else _family_offset_map(family_offset_rotation)
    )
    try:
        alpha, calibrations = _calibration_for_scenario(
            scenario, calibration_size, offsets
        )
    except InfeasibleCalibration as exc:
        return {
            "scenario_id": scenario.scenario_id,
            "scenario": scenario.canonical_dict(),
            "status": "INFEASIBLE",
            "reason": "probability_support",
            "group": exc.group,
            "requested_target": exc.target,
            "attainable_range": [exc.attainable_min, exc.attainable_max],
        }

    baseline_sd, treatment_sd = HETEROGENEITY[scenario.heterogeneity]
    rng = np.random.Generator(
        np.random.PCG64DXSM(np.random.SeedSequence(_scenario_entropy(scenario, MASTER_ENTROPY)))
    )
    n_studies = scenario.studies
    all_scaled: list[np.ndarray] = []
    family_columns: dict[str, list[np.ndarray]] = defaultdict(list)
    true_group_delta: dict[str, float] = {}

    for group in scenario.groups:
        shape = (n_studies, group.count)
        p_text = logistic(
            alpha
            + offsets.get(group.family, 0.0)
            + baseline_sd * rng.normal(size=shape)
        )
        if scenario.sharp_null:
            p_hybrid = p_text.copy()
        else:
            p_hybrid = logistic(
                logit(p_text)
                + calibrations[group.name].shift
                + treatment_sd * rng.normal(size=shape)
            )
        text_passes = beta_binomial_counts(
            rng, p_text, scenario.replicates, scenario.rho
        )
        hybrid_passes = beta_binomial_counts(
            rng, p_hybrid, scenario.replicates, scenario.rho
        )
        scaled = hybrid_passes.astype(np.int16) - text_passes.astype(np.int16)
        all_scaled.append(scaled)
        family_columns[group.family].append(scaled)
        true_group_delta[group.name] = calibrations[group.name].realized_delta

    scaled_matrix = np.concatenate(all_scaled, axis=1)
    delta_hat = scaled_matrix.mean(axis=1) / scenario.replicates
    p_values = exact_sign_flip_pvalues(scaled_matrix)
    detection = p_values < 0.05
    practical = delta_hat >= 0.15
    h1_pass = detection & practical

    metrics: dict[str, Any] = {
        "p_detection": _probability_summary(detection),
        "p_estimate_ge_015": _probability_summary(practical),
        "p_h1_pass": _probability_summary(h1_pass),
        "delta_hat_mean": float(np.mean(delta_hat)),
        "delta_hat_sd": float(np.std(delta_hat, ddof=1)) if n_studies > 1 else 0.0,
    }

    if scenario.kind in {"applicable", "size"} and set(family_columns) >= set(FAMILIES):
        family_hat = {
            family: np.concatenate(columns, axis=1).mean(axis=1) / scenario.replicates
            for family, columns in family_columns.items()
            if family in FAMILIES
        }
        breadth = (
            sum((values >= 0.10).astype(np.int8) for values in family_hat.values()) >= 2
        ) & (np.minimum.reduce(list(family_hat.values())) >= -0.10)
        metrics["p_breadth_pass"] = _probability_summary(breadth)
        metrics["family_delta_hat_mean"] = {
            family: float(np.mean(values)) for family, values in family_hat.items()
        }

    if scenario.kind == "neutral":
        safety = delta_hat >= -0.10
        metrics["p_neutral_safety_pass"] = _probability_summary(safety)
        metrics["p_neutral_safety_fail"] = _probability_summary(~safety)

    realized_family: dict[str, float] = {}
    for family in {group.family for group in scenario.groups}:
        relevant = [group for group in scenario.groups if group.family == family]
        denominator = sum(group.count for group in relevant)
        realized_family[family] = sum(
            group.count * true_group_delta[group.name] for group in relevant
        ) / denominator
    total_tasks = sum(group.count for group in scenario.groups)
    realized_overall = sum(
        group.count * true_group_delta[group.name] for group in scenario.groups
    ) / total_tasks

    return {
        "scenario_id": scenario.scenario_id,
        "scenario": scenario.canonical_dict(),
        "status": "OK",
        "baseline_alpha": alpha,
        "family_offsets": offsets,
        "calibrations": {name: asdict(value) for name, value in calibrations.items()},
        "realized_group_delta": true_group_delta,
        "realized_family_delta": realized_family,
        "realized_overall_delta": realized_overall,
        "metrics": metrics,
        "rng": {
            "generator": "PCG64DXSM",
            "master_entropy": MASTER_ENTROPY,
            "calibration_entropy": CALIBRATION_ENTROPY,
            "scenario_sha256": hashlib.sha256(
                scenario.canonical_json().encode("utf-8")
            ).hexdigest(),
        },
    }


def _probability_summary(values: np.ndarray) -> dict[str, Any]:
    total = int(values.size)
    successes = int(np.count_nonzero(values))
    low, high = wilson_interval(successes, total)
    return {
        "successes": successes,
        "total": total,
        "estimate": successes / total,
        "wilson_95": [low, high],
    }


def run_scenarios(
    scenarios: Sequence[Scenario],
    *,
    calibration_size: int,
    workers: int = 1,
) -> list[dict[str, Any]]:
    if workers <= 1:
        return [
            run_scenario(scenario, calibration_size=calibration_size)
            for scenario in scenarios
        ]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(run_scenario, scenario, calibration_size=calibration_size)
            for scenario in scenarios
        ]
        return [future.result() for future in futures]


def family_targets(
    pattern: str, overall_delta: float, inactive: str | None = None
) -> dict[str, float]:
    if pattern == "distributed":
        return {family: overall_delta for family in FAMILIES}
    if pattern == "two_family":
        if inactive not in FAMILIES:
            raise ValueError("two_family requires an inactive family")
        return {
            family: (0.0 if family == inactive else 1.5 * overall_delta)
            for family in FAMILIES
        }
    if pattern == "set_effect_only":
        return {
            "set_effect": 3.0 * overall_delta,
            "rename_entity": 0.0,
            "migrate_signature": 0.0,
        }
    raise ValueError(f"unknown pattern {pattern!r}")


def family_scenario(
    scenario_id: str,
    *,
    baseline: float,
    heterogeneity: str,
    n_per_family: int,
    pattern: str,
    overall_delta: float,
    studies: int,
    inactive: str | None = None,
    kind: str = "applicable",
    classification: str = "engineering",
) -> Scenario:
    targets = family_targets(pattern, overall_delta, inactive)
    return Scenario(
        scenario_id=scenario_id,
        kind=kind,
        baseline=baseline,
        heterogeneity=heterogeneity,
        groups=tuple(
            EffectGroup(family, family, n_per_family, targets[family])
            for family in FAMILIES
        ),
        studies=studies,
        classification=classification,
    )


def smoke_scenarios(studies: int = 200) -> list[Scenario]:
    return [
        Scenario(
            "smoke-sharp-null",
            "size",
            0.60,
            "low",
            tuple(EffectGroup(f, f, 4, 0.0) for f in FAMILIES),
            studies,
            sharp_null=True,
        ),
        Scenario(
            "smoke-weak-null",
            "size",
            0.60,
            "e4_like",
            (
                EffectGroup("set-pos", "set_effect", 4, 0.15),
                EffectGroup("rename-zero", "rename_entity", 4, 0.0),
                EffectGroup("migrate-neg", "migrate_signature", 4, -0.15),
            ),
            studies,
        ),
        family_scenario(
            "smoke-distributed",
            baseline=0.60,
            heterogeneity="low",
            n_per_family=4,
            pattern="distributed",
            overall_delta=0.15,
            studies=studies,
        ),
        family_scenario(
            "smoke-set-only",
            baseline=0.40,
            heterogeneity="low",
            n_per_family=4,
            pattern="set_effect_only",
            overall_delta=0.10,
            studies=studies,
        ),
        Scenario(
            "smoke-neutral-harm",
            "neutral",
            0.60,
            "low",
            (EffectGroup("neutral", "neutral", 6, -0.15),),
            studies,
        ),
    ]


def _load_scenarios(path: Path) -> tuple[list[Scenario], int, str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    phase = payload.get("phase")
    if phase not in {"size_validation", "operating_characteristics"}:
        raise SimulationError(
            "full config phase must be size_validation or operating_characteristics"
        )
    scenarios = []
    for item in payload["scenarios"]:
        scenario_item = dict(item)
        groups = tuple(EffectGroup(**group) for group in scenario_item.pop("groups"))
        scenarios.append(Scenario(groups=groups, **scenario_item))
    return scenarios, int(payload.get("calibration_size", 1_000_000)), phase


def _load_environment_lock(path: Path = ENVIRONMENT_LOCK_PATH) -> dict[str, str]:
    if not path.is_file():
        raise _binding_hold([f"environment lock missing: {path}"])
    payload = json.loads(path.read_text(encoding="utf-8"))
    current = _current_environment()
    if payload != current:
        differing = sorted(
            key
            for key in set(payload) | set(current)
            if payload.get(key) != current.get(key)
        )
        raise _binding_hold([f"live environment differs at {','.join(differing)}"])
    return payload


def _build_run_binding(
    config_path: Path,
    environment_lock_path: Path = ENVIRONMENT_LOCK_PATH,
) -> dict[str, Any]:
    scenarios, calibration_size, phase = _load_scenarios(config_path)
    if not scenarios:
        raise _binding_hold(["configuration has no scenarios"])
    studies = {scenario.studies for scenario in scenarios}
    if len(studies) != 1:
        raise _binding_hold(["studies-per-scenario is not constant"])
    environment = _load_environment_lock(environment_lock_path)
    return {
        "phase": phase,
        "script_sha256": _script_sha256(),
        "config_sha256": _sha256_file(config_path),
        "power_spec_sha256": _sha256_file(POWER_SPEC_PATH),
        "preregistration_sha256": _sha256_file(PREREGISTRATION_PATH),
        "environment_lock_sha256": _sha256_file(environment_lock_path),
        "expected_scenario_count": len(scenarios),
        "expected_studies_per_scenario": next(iter(studies)),
        "expected_calibration_size": calibration_size,
        "environment": environment,
    }


def _authorization_binding_mismatches(
    payload: Mapping[str, Any], expected: Mapping[str, Any]
) -> list[str]:
    return [
        field
        for field in BINDING_FIELDS
        if payload.get(field) != expected.get(field)
    ]


def _verify_full_authorization(
    path: Path | None, expected_binding: Mapping[str, Any] | None = None
) -> dict[str, Any]:
    if path is None or not path.is_file():
        raise _binding_hold(["full-mode authorization record is missing"])
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("authorization") != FULL_AUTHORIZATION:
        raise _binding_hold(["authorization token is absent or invalid"])
    if payload.get("status") != "AUTHORIZED":
        raise _binding_hold(["authorization status is not AUTHORIZED"])
    if expected_binding is None:
        raise _binding_hold(["expected run binding was not supplied"])
    mismatches = _authorization_binding_mismatches(payload, expected_binding)
    if mismatches:
        raise _binding_hold([f"mismatched fields: {','.join(mismatches)}"])
    return payload


def _script_sha256() -> str:
    return _sha256_file(SCRIPT_PATH)


def _verify_size_validation_record(
    path: Path | None,
    size_config_path: Path | None,
    size_results_path: Path | None,
) -> dict[str, Any]:
    if path is None or not path.is_file():
        raise SimulationError("operating-characteristics phase requires a size-validation record")
    if size_config_path is None or not size_config_path.is_file():
        raise _binding_hold(["frozen size-validation config is missing"])
    if size_results_path is None or not size_results_path.is_file():
        raise _binding_hold(["frozen size-validation results are missing"])
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("status") != "PASS":
        raise SimulationError("primary-test size validation has not passed")
    size_binding = _build_run_binding(size_config_path)
    if size_binding["phase"] != "size_validation":
        raise _binding_hold(["historical size config has wrong phase"])
    expected = {
        "phase": "size_validation",
        "script_sha256": size_binding["script_sha256"],
        "size_config_sha256": size_binding["config_sha256"],
        "size_results_sha256": _sha256_file(size_results_path),
        "power_spec_sha256": size_binding["power_spec_sha256"],
        "preregistration_sha256": size_binding["preregistration_sha256"],
        "environment_lock_sha256": size_binding["environment_lock_sha256"],
        "expected_scenario_count": size_binding["expected_scenario_count"],
        "expected_studies_per_scenario": size_binding[
            "expected_studies_per_scenario"
        ],
        "expected_calibration_size": size_binding["expected_calibration_size"],
        "environment": size_binding["environment"],
    }
    mismatches = [
        key for key, value in expected.items() if payload.get(key) != value
    ]
    result_payload = json.loads(size_results_path.read_text(encoding="utf-8"))
    scenarios, _, _ = _load_scenarios(size_config_path)
    expected_ids = [scenario.scenario_id for scenario in scenarios]
    actual_ids = [result.get("scenario_id") for result in result_payload]
    if actual_ids != expected_ids:
        mismatches.append("size_results_scenario_sequence")
    if mismatches:
        raise _binding_hold([f"historical size inputs mismatch: {','.join(mismatches)}"])
    return payload


def _size_validation_summary(
    results: Sequence[Mapping[str, Any]],
    binding: Mapping[str, Any],
    results_sha256: str,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    for result in results:
        if result.get("status") != "OK":
            checks.append(
                {
                    "scenario_id": result.get("scenario_id"),
                    "pass": False,
                    "reason": result.get("reason", "non-OK terminal"),
                }
            )
            continue
        detection = result["metrics"]["p_detection"]
        estimate = float(detection["estimate"])
        low, high = [float(value) for value in detection["wilson_95"]]
        passed = estimate <= 0.055 and low <= 0.05
        checks.append(
            {
                "scenario_id": result["scenario_id"],
                "estimate": estimate,
                "wilson_95": [low, high],
                "pass": passed,
            }
        )
    passed_all = bool(checks) and all(check["pass"] for check in checks)
    return {
        "status": "PASS" if passed_all else "HOLD_E5_PRIMARY_TEST_WEAK_NULL_SIZE",
        "phase": "size_validation",
        "script_sha256": binding["script_sha256"],
        "size_config_sha256": binding["config_sha256"],
        "size_results_sha256": results_sha256,
        "power_spec_sha256": binding["power_spec_sha256"],
        "preregistration_sha256": binding["preregistration_sha256"],
        "environment_lock_sha256": binding["environment_lock_sha256"],
        "expected_scenario_count": binding["expected_scenario_count"],
        "expected_studies_per_scenario": binding["expected_studies_per_scenario"],
        "expected_calibration_size": binding["expected_calibration_size"],
        "environment": binding["environment"],
        "observed_scenario_count": len(checks),
        "checks": checks,
    }


def _write_outputs(
    output_dir: Path,
    mode: str,
    scenarios: Sequence[Scenario],
    results: Sequence[Mapping[str, Any]],
    calibration_size: int,
    workers: int,
    phase: str,
    run_binding: Mapping[str, Any],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    config = {
        "mode": mode,
        "phase": phase,
        "engineering_only": mode == "smoke",
        "calibration_size": calibration_size,
        "workers": workers,
        "scenarios": [scenario.canonical_dict() for scenario in scenarios],
    }
    (output_dir / "POWER-SIMULATION-CONFIG.json").write_text(
        json.dumps(config, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    run_binding_id = hashlib.sha256(
        json.dumps(run_binding, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    bound_results = [dict(result, run_binding_id=run_binding_id) for result in results]
    results_path = output_dir / "POWER-SIMULATION-RESULTS.json"
    results_path.write_text(
        json.dumps(bound_results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary_fields = [
        "scenario_id",
        "status",
        "kind",
        "baseline",
        "heterogeneity",
        "task_count",
        "studies",
        "realized_overall_delta",
        "p_detection",
        "p_h1_pass",
        "p_breadth_pass",
        "p_neutral_safety_pass",
        "reason",
    ]
    with (output_dir / "POWER-SIMULATION-SUMMARY.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=summary_fields)
        writer.writeheader()
        for result in bound_results:
            scenario_payload = result["scenario"]
            metrics = result.get("metrics", {})
            writer.writerow(
                {
                    "scenario_id": result["scenario_id"],
                    "status": result["status"],
                    "kind": scenario_payload["kind"],
                    "baseline": scenario_payload["baseline"],
                    "heterogeneity": scenario_payload["heterogeneity"],
                    "task_count": sum(group["count"] for group in scenario_payload["groups"]),
                    "studies": scenario_payload["studies"],
                    "realized_overall_delta": result.get("realized_overall_delta", ""),
                    "p_detection": metrics.get("p_detection", {}).get("estimate", ""),
                    "p_h1_pass": metrics.get("p_h1_pass", {}).get("estimate", ""),
                    "p_breadth_pass": metrics.get("p_breadth_pass", {}).get("estimate", ""),
                    "p_neutral_safety_pass": metrics.get(
                        "p_neutral_safety_pass", {}
                    ).get("estimate", ""),
                    "reason": result.get("reason", ""),
                }
            )

    report_lines = [
        "# E5 power-simulation report",
        "",
        f"> Mode: **{mode.upper()}**",
        f"> Engineering only: **{'YES' if mode == 'smoke' else 'NO'}**",
        "",
        "| Scenario | Status | Realized delta | Detection | H1 | Breadth | Neutral safety |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for result in bound_results:
        metrics = result.get("metrics", {})
        value = lambda name: metrics.get(name, {}).get("estimate", "—")
        realized = result.get("realized_overall_delta", "—")
        report_lines.append(
            (
                "| {scenario} | {status} | {realized} | {detection} | {h1} "
                "| {breadth} | {neutral} |"
            ).format(
                scenario=result["scenario_id"],
                status=result["status"],
                realized=f"{realized:.4f}" if isinstance(realized, float) else realized,
                detection=_format_metric(value("p_detection")),
                h1=_format_metric(value("p_h1_pass")),
                breadth=_format_metric(value("p_breadth_pass")),
                neutral=_format_metric(value("p_neutral_safety_pass")),
            )
        )
    report_lines.extend(
        [
            "",
            "Smoke outputs are engineering validation only and cannot select the E5 design.",
            "",
        ]
    )
    (output_dir / "POWER-SIMULATION-REPORT.md").write_text(
        "\n".join(report_lines), encoding="utf-8"
    )

    integrity = {
        "mode": mode,
        "phase": phase,
        "engineering_only": mode == "smoke",
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scenario_count": len(scenarios),
        "all_terminal": all(
            result.get("status") in {"OK", "INFEASIBLE"}
            for result in bound_results
        ),
        "script_sha256": _script_sha256(),
        "run_binding_id": run_binding_id,
        "run_binding": dict(run_binding),
    }
    (output_dir / "POWER-SIMULATION-INTEGRITY.json").write_text(
        json.dumps(integrity, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    if phase == "size_validation":
        (output_dir / "PRIMARY-TEST-SIZE-VALIDATION.json").write_text(
            json.dumps(
                _size_validation_summary(
                    bound_results,
                    run_binding,
                    _sha256_file(results_path),
                ),
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )


def _format_metric(value: Any) -> str:
    return f"{value:.3f}" if isinstance(value, float) else str(value)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("smoke", "full"), required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--authorization-record", type=Path)
    parser.add_argument("--size-validation-record", type=Path)
    parser.add_argument("--size-validation-config", type=Path)
    parser.add_argument("--size-validation-results", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--smoke-studies", type=int, default=200)
    parser.add_argument("--smoke-calibration-size", type=int, default=20_000)
    args = parser.parse_args(argv)

    if args.mode == "full":
        if args.config is None:
            raise SimulationError("full mode requires --config")
        scenarios, calibration_size, phase = _load_scenarios(args.config)
        run_binding = _build_run_binding(args.config)
        _verify_full_authorization(args.authorization_record, run_binding)
        if phase == "size_validation" and any(
            scenario.kind != "size" for scenario in scenarios
        ):
            raise SimulationError("size-validation config may contain only size scenarios")
        if phase == "operating_characteristics":
            _verify_size_validation_record(
                args.size_validation_record,
                args.size_validation_config,
                args.size_validation_results,
            )
    else:
        scenarios = smoke_scenarios(args.smoke_studies)
        calibration_size = args.smoke_calibration_size
        phase = "smoke"
        run_binding = {
            "phase": phase,
            "script_sha256": _script_sha256(),
            "expected_scenario_count": len(scenarios),
            "expected_studies_per_scenario": args.smoke_studies,
            "expected_calibration_size": calibration_size,
            "environment": _current_environment(),
        }

    results = run_scenarios(
        scenarios, calibration_size=calibration_size, workers=args.workers
    )
    _write_outputs(
        args.output_dir,
        args.mode,
        scenarios,
        results,
        calibration_size,
        args.workers,
        phase,
        run_binding,
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SimulationError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)
