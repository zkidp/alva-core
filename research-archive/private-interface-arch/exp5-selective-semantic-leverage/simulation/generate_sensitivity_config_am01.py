#!/usr/bin/env python3
"""Generate the P0-22 sensitivity config for the selected N=120/48 design.

Independent of generate_configs.py. Produces SENSITIVITY-CONFIG-AM01.json with
216 scenarios; never modifies any frozen artifact or the simulator.
"""

from __future__ import annotations

import argparse
import itertools
import json
from dataclasses import replace
from pathlib import Path
from typing import Sequence

from power_simulation import EffectGroup, FAMILIES, Scenario, family_scenario


APPLICABLE_PER_FAMILY = 40
NEUTRAL_N = 48
BASELINES = (0.40, 0.60, 0.80)
HETEROGENEITY = ("low", "e4_like", "high")
TRUE_EFFECTS = (0.10, 0.15, 0.20, 0.25)
NEUTRAL_EFFECTS = (0.00, -0.05, -0.10, -0.15)


def _slug(value: float) -> str:
    return f"{value:+.2f}".replace("+", "p").replace("-", "m").replace(".", "")


def _family_groups(
    prefix: str, n_per_family: int, targets: dict[str, float]
) -> tuple[EffectGroup, ...]:
    return tuple(
        EffectGroup(f"{prefix}-{family}", family, n_per_family, targets[family])
        for family in FAMILIES
    )


def _high_heterogeneity(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for baseline, effect in itertools.product(BASELINES, TRUE_EFFECTS):
        base = (
            f"power-n{APPLICABLE_PER_FAMILY}-b{int(baseline*100)}-high"
            f"-d{_slug(effect)}"
        )
        scenarios.append(
            family_scenario(
                f"{base}-distributed",
                baseline=baseline,
                heterogeneity="high",
                n_per_family=APPLICABLE_PER_FAMILY,
                pattern="distributed",
                overall_delta=effect,
                studies=studies,
                classification="diagnostic",
            )
        )
        for inactive in FAMILIES:
            scenarios.append(
                family_scenario(
                    f"{base}-two-inactive-{inactive}",
                    baseline=baseline,
                    heterogeneity="high",
                    n_per_family=APPLICABLE_PER_FAMILY,
                    pattern="two_family",
                    inactive=inactive,
                    overall_delta=effect,
                    studies=studies,
                    classification="diagnostic",
                )
            )
        scenarios.append(
            family_scenario(
                f"{base}-set-only",
                baseline=baseline,
                heterogeneity="high",
                n_per_family=APPLICABLE_PER_FAMILY,
                pattern="set_effect_only",
                overall_delta=effect,
                studies=studies,
                classification="diagnostic",
            )
        )
    for baseline, effect in itertools.product(BASELINES, NEUTRAL_EFFECTS):
        scenarios.append(
            Scenario(
                (
                    f"neutral-n{NEUTRAL_N}-b{int(baseline*100)}-high"
                    f"-d{_slug(effect)}"
                ),
                "neutral",
                baseline,
                "high",
                (EffectGroup("neutral", "neutral", NEUTRAL_N, effect),),
                studies,
                classification="diagnostic",
            )
        )
    return scenarios


def _rotated_offsets(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    patterns = (
        "distributed",
        "two-inactive-set_effect",
        "two-inactive-rename_entity",
        "two-inactive-migrate_signature",
    )
    for baseline, effect, rotation in itertools.product(
        (0.60, 0.80), (0.15, 0.20), (0, 1, 2)
    ):
        for pattern in patterns:
            inactive = None
            if pattern.startswith("two-inactive-"):
                inactive = pattern.removeprefix("two-inactive-")
            scenario = family_scenario(
                (
                    f"power-n{APPLICABLE_PER_FAMILY}-b{int(baseline*100)}-low"
                    f"-d{_slug(effect)}-{pattern}-offsetrot{rotation}"
                ),
                baseline=baseline,
                heterogeneity="low",
                n_per_family=APPLICABLE_PER_FAMILY,
                pattern="two_family" if inactive else "distributed",
                inactive=inactive,
                overall_delta=effect,
                studies=studies,
                classification="sensitivity",
            )
            scenarios.append(scenario)
    return scenarios


def _icc_overdispersion(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for baseline, het, effect, rho in itertools.product(
        BASELINES, ("low", "e4_like"), (0.15, 0.20), (0.05, 0.15)
    ):
        scenario = family_scenario(
            (
                f"power-n{APPLICABLE_PER_FAMILY}-b{int(baseline*100)}-{het}"
                f"-d{_slug(effect)}-distributed-icc{int(rho*100)}"
            ),
            baseline=baseline,
            heterogeneity=het,
            n_per_family=APPLICABLE_PER_FAMILY,
            pattern="distributed",
            overall_delta=effect,
            studies=studies,
            classification="sensitivity",
        )
        scenarios.append(replace(scenario, rho=rho))
    return scenarios


def _one_family_harm(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for baseline, het, harmed in itertools.product(
        BASELINES, ("low", "e4_like"), FAMILIES
    ):
        targets = {family: 0.0 for family in FAMILIES}
        others = [f for f in FAMILIES if f != harmed]
        targets[harmed] = -0.10
        for other in others:
            targets[other] = 0.275  # 2*0.275 - 0.10 = 0.45; /3 = 0.15
        scenario = Scenario(
            (
                f"power-n{APPLICABLE_PER_FAMILY}-b{int(baseline*100)}-{het}"
                f"-dp015-harm-{harmed}"
            ),
            "applicable",
            baseline,
            het,
            _family_groups("harm", APPLICABLE_PER_FAMILY, targets),
            studies,
            classification="sensitivity",
        )
        scenarios.append(scenario)
    return scenarios


def _asymmetric_effects(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for baseline, het, rotation in itertools.product(
        BASELINES, ("low", "e4_like"), (0, 1, 2)
    ):
        values = (0.05, 0.20, 0.20)
        targets = {
            family: values[(i + rotation) % 3]
            for i, family in enumerate(FAMILIES)
        }
        scenario = Scenario(
            (
                f"power-n{APPLICABLE_PER_FAMILY}-b{int(baseline*100)}-{het}"
                f"-dp015-asym-rot{rotation}"
            ),
            "applicable",
            baseline,
            het,
            _family_groups("asym", APPLICABLE_PER_FAMILY, targets),
            studies,
            classification="sensitivity",
        )
        scenarios.append(scenario)
    return scenarios


def _ceiling_baseline_80(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    patterns = (
        "distributed",
        "two-inactive-set_effect",
        "two-inactive-rename_entity",
        "two-inactive-migrate_signature",
    )
    for effect, het, pattern in itertools.product(
        (0.15, 0.20, 0.25), HETEROGENEITY, patterns
    ):
        inactive = None
        if pattern.startswith("two-inactive-"):
            inactive = pattern.removeprefix("two-inactive-")
        scenario = family_scenario(
            (
                f"power-n{APPLICABLE_PER_FAMILY}-b80-{het}"
                f"-d{_slug(effect)}-{pattern}-ceil"
            ),
            baseline=0.80,
            heterogeneity=het,
            n_per_family=APPLICABLE_PER_FAMILY,
            pattern="two_family" if inactive else "distributed",
            inactive=inactive,
            overall_delta=effect,
            studies=studies,
            classification="sensitivity",
        )
        scenarios.append(scenario)
    return scenarios


def sensitivity_scenarios(studies: int = 20_000) -> list[Scenario]:
    scenarios = []
    scenarios += _high_heterogeneity(studies)
    scenarios += _rotated_offsets(studies)
    scenarios += _icc_overdispersion(studies)
    scenarios += _one_family_harm(studies)
    scenarios += _asymmetric_effects(studies)
    scenarios += _ceiling_baseline_80(studies)
    return scenarios


def validate_grid(scenarios: Sequence[Scenario]) -> None:
    expected = 204 + 12
    if len(scenarios) != expected:
        raise ValueError(f"sensitivity grid {len(scenarios)} != {expected}")
    ids = [scenario.scenario_id for scenario in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("sensitivity scenario IDs are not unique")
    for scenario in scenarios:
        scenario.validate()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--studies", type=int, default=20_000)
    parser.add_argument("--calibration-size", type=int, default=1_000_000)
    args = parser.parse_args(argv)

    scenarios = sensitivity_scenarios(args.studies)
    validate_grid(scenarios)
    payload = {
        "phase": "sensitivity",
        "calibration_size": args.calibration_size,
        "selected_applicable_n": 120,
        "selected_neutral_n": 48,
        "scenarios": [scenario.canonical_dict() for scenario in scenarios],
    }
    args.output.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
