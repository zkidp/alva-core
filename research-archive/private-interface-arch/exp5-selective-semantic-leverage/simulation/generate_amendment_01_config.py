#!/usr/bin/env python3
"""Generate the E5 POWER-GRID-AMENDMENT-01 extension OC config.

Independent of generate_configs.py. Produces only the new candidate-N OC
scenarios; never touches Grid-01 config, size config, or any frozen artifact.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Sequence

from power_simulation import EffectGroup, FAMILIES, Scenario, family_scenario


AM01_N_PER_FAMILY = (27, 30, 33, 36, 40, 45, 50)
AM01_NEUTRAL_N = (42, 48, 54, 60, 66, 72)
BASELINES = (0.40, 0.60, 0.80)
HETEROGENEITY = ("low", "e4_like", "high")
TRUE_EFFECTS = (0.10, 0.15, 0.20, 0.25)
NEUTRAL_EFFECTS = (0.00, -0.05, -0.10, -0.15)


def _slug(value: float) -> str:
    return f"{value:+.2f}".replace("+", "p").replace("-", "m").replace(".", "")


def amendment_01_scenarios(studies: int = 20_000) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for n_per_family, baseline, heterogeneity, effect in itertools.product(
        AM01_N_PER_FAMILY, BASELINES, HETEROGENEITY, TRUE_EFFECTS
    ):
        base = (
            f"power-n{n_per_family}-b{int(baseline*100)}-{heterogeneity}"
            f"-d{_slug(effect)}"
        )
        core_classification = (
            "core" if heterogeneity in {"low", "e4_like"} else "diagnostic"
        )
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
        AM01_NEUTRAL_N, BASELINES, HETEROGENEITY, NEUTRAL_EFFECTS
    ):
        scenarios.append(
            Scenario(
                (
                    f"neutral-n{n_neutral}-b{int(baseline*100)}-{heterogeneity}"
                    f"-d{_slug(effect)}"
                ),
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


def validate_grid(scenarios: Sequence[Scenario]) -> None:
    expected = (
        len(AM01_N_PER_FAMILY)
        * len(BASELINES)
        * len(HETEROGENEITY)
        * len(TRUE_EFFECTS)
        * 5
        + len(AM01_NEUTRAL_N)
        * len(BASELINES)
        * len(HETEROGENEITY)
        * len(NEUTRAL_EFFECTS)
    )
    if len(scenarios) != expected:
        raise ValueError(f"extension grid {len(scenarios)} != {expected}")
    ids = [scenario.scenario_id for scenario in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("extension scenario IDs are not unique")
    for scenario in scenarios:
        scenario.validate()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--studies", type=int, default=20_000)
    parser.add_argument("--calibration-size", type=int, default=1_000_000)
    args = parser.parse_args(argv)

    scenarios = amendment_01_scenarios(args.studies)
    validate_grid(scenarios)
    payload = {
        "phase": "operating_characteristics",
        "calibration_size": args.calibration_size,
        "scenarios": [scenario.canonical_dict() for scenario in scenarios],
    }
    args.output.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
