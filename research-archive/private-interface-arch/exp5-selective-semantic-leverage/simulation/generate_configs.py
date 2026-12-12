#!/usr/bin/env python3
"""Generate draft full-grid configs without executing the E5 simulation."""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Sequence

from power_simulation import EffectGroup, FAMILIES, Scenario, family_scenario


N_PER_FAMILY = (10, 12, 15, 18, 20, 24)
NEUTRAL_N = (18, 24, 30, 36)
BASELINES = (0.40, 0.60, 0.80)
HETEROGENEITY = ("low", "e4_like", "high")
TRUE_EFFECTS = (0.10, 0.15, 0.20, 0.25)
NEUTRAL_EFFECTS = (0.00, -0.05, -0.10, -0.15)


def _slug(value: float) -> str:
    return f"{value:+.2f}".replace("+", "p").replace("-", "m").replace(".", "")


def _family_groups(
    prefix: str,
    n_per_family: int,
    targets: dict[str, float],
) -> tuple[EffectGroup, ...]:
    return tuple(
        EffectGroup(f"{prefix}-{family}", family, n_per_family, targets[family])
        for family in FAMILIES
    )


def _within_family_weak_groups(n_per_family: int) -> tuple[EffectGroup, ...]:
    groups: list[EffectGroup] = []
    half = n_per_family // 2
    for family in FAMILIES:
        groups.append(EffectGroup(f"{family}-positive", family, half, 0.15))
        groups.append(EffectGroup(f"{family}-negative", family, half, -0.15))
        if n_per_family % 2:
            groups.append(EffectGroup(f"{family}-zero", family, 1, 0.0))
    return tuple(groups)


def size_validation_scenarios(studies: int = 100_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    weak_permutations = sorted(set(itertools.permutations((0.15, 0.0, -0.15))))
    skew_permutations = sorted(set(itertools.permutations((0.10, 0.10, -0.20))))
    for n_per_family, baseline, heterogeneity in itertools.product(
        N_PER_FAMILY, BASELINES, HETEROGENEITY
    ):
        stem = f"size-n{n_per_family}-b{int(baseline*100)}-{heterogeneity}"
        scenarios.append(
            Scenario(
                f"{stem}-sharp",
                "size",
                baseline,
                heterogeneity,
                tuple(EffectGroup(f, f, n_per_family, 0.0) for f in FAMILIES),
                studies,
                sharp_null=True,
                classification="size_validation",
            )
        )
        for index, values in enumerate(weak_permutations, start=1):
            targets = dict(zip(FAMILIES, values, strict=True))
            scenarios.append(
                Scenario(
                    f"{stem}-weak-a-{index}",
                    "size",
                    baseline,
                    heterogeneity,
                    _family_groups("weak-a", n_per_family, targets),
                    studies,
                    classification="size_validation",
                )
            )
        for index, values in enumerate(skew_permutations, start=1):
            targets = dict(zip(FAMILIES, values, strict=True))
            scenarios.append(
                Scenario(
                    f"{stem}-weak-b-{index}",
                    "size",
                    baseline,
                    heterogeneity,
                    _family_groups("weak-b", n_per_family, targets),
                    studies,
                    classification="size_validation",
                )
            )
        scenarios.append(
            Scenario(
                f"{stem}-weak-within",
                "size",
                baseline,
                heterogeneity,
                _within_family_weak_groups(n_per_family),
                studies,
                classification="size_validation",
            )
        )
    return scenarios


def operating_characteristic_scenarios(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for n_per_family, baseline, heterogeneity, effect in itertools.product(
        N_PER_FAMILY, BASELINES, HETEROGENEITY, TRUE_EFFECTS
    ):
        base = f"power-n{n_per_family}-b{int(baseline*100)}-{heterogeneity}-d{_slug(effect)}"
        core_heterogeneity = heterogeneity in {"low", "e4_like"}
        core_classification = "core" if core_heterogeneity else "diagnostic"
        scenarios.append(
            family_scenario(
                f"{base}-distributed",
                baseline=baseline,
                heterogeneity=heterogeneity,
                n_per_family=n_per_family,
                pattern="distributed",
                overall_delta=effect,
                studies=studies,
                classification=core_classification,
            )
        )
        for inactive in FAMILIES:
            scenarios.append(
                family_scenario(
                    f"{base}-two-inactive-{inactive}",
                    baseline=baseline,
                    heterogeneity=heterogeneity,
                    n_per_family=n_per_family,
                    pattern="two_family",
                    inactive=inactive,
                    overall_delta=effect,
                    studies=studies,
                    classification=core_classification,
                )
            )
        scenarios.append(
            family_scenario(
                f"{base}-set-only",
                baseline=baseline,
                heterogeneity=heterogeneity,
                n_per_family=n_per_family,
                pattern="set_effect_only",
                overall_delta=effect,
                studies=studies,
                classification="diagnostic",
            )
        )

    for n_neutral, baseline, heterogeneity, effect in itertools.product(
        NEUTRAL_N, BASELINES, HETEROGENEITY, NEUTRAL_EFFECTS
    ):
        scenarios.append(
            Scenario(
                f"neutral-n{n_neutral}-b{int(baseline*100)}-{heterogeneity}-d{_slug(effect)}",
                "neutral",
                baseline,
                heterogeneity,
                (EffectGroup("neutral", "neutral", n_neutral, effect),),
                studies,
                classification=(
                    "core" if heterogeneity in {"low", "e4_like"} else "diagnostic"
                ),
            )
        )
    return scenarios


def validate_grid(size: Sequence[Scenario], operating: Sequence[Scenario]) -> None:
    expected_size = len(N_PER_FAMILY) * len(BASELINES) * len(HETEROGENEITY) * 11
    expected_operating = (
        len(N_PER_FAMILY)
        * len(BASELINES)
        * len(HETEROGENEITY)
        * len(TRUE_EFFECTS)
        * 5
        + len(NEUTRAL_N)
        * len(BASELINES)
        * len(HETEROGENEITY)
        * len(NEUTRAL_EFFECTS)
    )
    if len(size) != expected_size:
        raise ValueError(f"size grid {len(size)} != {expected_size}")
    if len(operating) != expected_operating:
        raise ValueError(f"operating grid {len(operating)} != {expected_operating}")
    all_scenarios = [*size, *operating]
    ids = [scenario.scenario_id for scenario in all_scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("scenario IDs are not unique")
    for scenario in all_scenarios:
        scenario.validate()
    for scenario in size:
        realized_target = sum(g.count * g.target_delta for g in scenario.groups) / sum(
            g.count for g in scenario.groups
        )
        if not scenario.sharp_null and abs(realized_target) > 1e-12:
            raise ValueError(f"weak-null target is not zero: {scenario.scenario_id}")


def _payload(phase: str, scenarios: Sequence[Scenario], calibration_size: int) -> dict:
    return {
        "phase": phase,
        "calibration_size": calibration_size,
        "scenarios": [scenario.canonical_dict() for scenario in scenarios],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--size-studies", type=int, default=100_000)
    parser.add_argument("--operating-studies", type=int, default=20_000)
    parser.add_argument("--calibration-size", type=int, default=1_000_000)
    args = parser.parse_args()

    size = size_validation_scenarios(args.size_studies)
    operating = operating_characteristic_scenarios(args.operating_studies)
    validate_grid(size, operating)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "POWER-SIZE-VALIDATION-CONFIG.json").write_text(
        json.dumps(
            _payload("size_validation", size, args.calibration_size),
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "POWER-OPERATING-CHARACTERISTICS-CONFIG.json").write_text(
        json.dumps(
            _payload("operating_characteristics", operating, args.calibration_size),
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
