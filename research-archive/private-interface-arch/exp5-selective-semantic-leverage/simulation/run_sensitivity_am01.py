#!/usr/bin/env python3
"""P0-22 sensitivity execution harness (Amendment-01).

Runs the frozen simulator's run_scenario for each sensitivity scenario,
applying family_offset_rotation parsed from the scenario id and the rho from
the config bytes. Never modifies power_simulation.py or any frozen artifact.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from power_simulation import EffectGroup, Scenario, run_scenario


OFFSET_ROT_RE = re.compile(r"-offsetrot([012])$")


class SensitivityError(RuntimeError):
    pass


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rotation_from_id(scenario_id: str) -> int | None:
    match = OFFSET_ROT_RE.search(scenario_id)
    return int(match.group(1)) if match else None


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _current_environment() -> dict[str, str]:
    import sys as _sys
    return {
        "byteorder": _sys.byteorder,
        "machine": platform.machine(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "python": _sys.version,
        "python_implementation": platform.python_implementation(),
    }


def _load_environment_lock(path: Path) -> dict[str, str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    current = _current_environment()
    if payload != current:
        differing = sorted(
            key
            for key in set(payload) | set(current)
            if payload.get(key) != current.get(key)
        )
        raise SensitivityError(
            "HOLD_E5_SENSITIVITY_AUTHORIZATION_BINDING_MISMATCH: "
            f"live environment differs at {','.join(differing)}"
        )
    return payload


def _scenario_from_dict(item: dict[str, Any]) -> Scenario:
    groups = tuple(EffectGroup(**group) for group in item["groups"])
    return Scenario(groups=groups, **{k: v for k, v in item.items() if k != "groups"})


def _load_scenarios(path: Path) -> tuple[list[Scenario], list[int | None], int]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("phase") != "sensitivity":
        raise SensitivityError("config phase must be sensitivity")
    if payload.get("selected_applicable_n") != 120:
        raise SensitivityError("selected applicable N != 120")
    if payload.get("selected_neutral_n") != 48:
        raise SensitivityError("selected neutral N != 48")
    if int(payload.get("calibration_size", 0)) != 1_000_000:
        raise SensitivityError("calibration size != 1000000")
    scenarios = []
    rotations = []
    for item in payload["scenarios"]:
        if int(item.get("studies", 0)) != 20_000:
            raise SensitivityError(f"{item['scenario_id']} studies != 20000")
        scenario = _scenario_from_dict(item)
        scenarios.append(scenario)
        rotations.append(_rotation_from_id(scenario.scenario_id))
    if len(scenarios) != 216:
        raise SensitivityError(f"scenario count {len(scenarios)} != 216")
    ids = [scenario.scenario_id for scenario in scenarios]
    if len(ids) != len(set(ids)):
        raise SensitivityError("scenario IDs are not unique")
    applicable = sum(1 for s in scenarios if s.kind == "applicable")
    neutral = sum(1 for s in scenarios if s.kind == "neutral")
    if applicable != 204 or neutral != 12:
        raise SensitivityError(f"applicable/neutral = {applicable}/{neutral} != 204/12")
    for scenario in scenarios:
        total = sum(group.count for group in scenario.groups)
        expected = 120 if scenario.kind == "applicable" else 48
        if total != expected:
            raise SensitivityError(
                f"{scenario.scenario_id} task N {total} != {expected}"
            )
    return scenarios, rotations, 1_000_000


def _verify_bindings(
    task_count_freeze: dict[str, Any],
    size_record: dict[str, Any],
) -> None:
    if task_count_freeze.get("status") != "FROZEN":
        raise SensitivityError("task-count freeze status != FROZEN")
    if task_count_freeze.get("applicable_selected_n") != 120:
        raise SensitivityError("task-count freeze applicable != 120")
    if task_count_freeze.get("neutral_selected_n") != 48:
        raise SensitivityError("task-count freeze neutral != 48")
    if size_record.get("status") != "PASS":
        raise SensitivityError("R2 size record not PASS")
    if size_record.get("observed_scenario_count") != 594:
        raise SensitivityError("R2 size record observed != 594")


def build_run_binding(
    *,
    harness_path: Path,
    simulator_path: Path,
    generator_path: Path,
    sensitivity_design_path: Path,
    config_path: Path,
    task_count_freeze_path: Path,
    size_record_path: Path,
    power_spec_path: Path,
    preregistration_path: Path,
    environment_lock_path: Path,
) -> dict[str, Any]:
    return {
        "phase": "sensitivity",
        "harness_sha256": _sha256_file(harness_path),
        "simulator_sha256": _sha256_file(simulator_path),
        "generator_sha256": _sha256_file(generator_path),
        "sensitivity_design_sha256": _sha256_file(sensitivity_design_path),
        "config_sha256": _sha256_file(config_path),
        "task_count_freeze_sha256": _sha256_file(task_count_freeze_path),
        "r2_size_record_sha256": _sha256_file(size_record_path),
        "power_spec_sha256": _sha256_file(power_spec_path),
        "preregistration_sha256": _sha256_file(preregistration_path),
        "environment_lock_sha256": _sha256_file(environment_lock_path),
        "environment": _load_environment_lock(environment_lock_path),
        "expected_scenario_count": 216,
        "expected_studies_per_scenario": 20_000,
        "expected_calibration_size": 1_000_000,
        "selected_applicable_n": 120,
        "selected_neutral_n": 48,
    }


def _verify_authorization(
    authorization_path: Path, expected_binding: dict[str, Any]
) -> dict[str, Any]:
    if authorization_path is None or not authorization_path.is_file():
        raise SensitivityError(
            "HOLD_E5_SENSITIVITY_AUTHORIZATION_BINDING_MISMATCH: "
            "authorization record missing"
        )
    payload = json.loads(authorization_path.read_text(encoding="utf-8"))
    if payload.get("authorization") != "E5_SENSITIVITY_AM01_AUTHORIZED":
        raise SensitivityError(
            "HOLD_E5_SENSITIVITY_AUTHORIZATION_BINDING_MISMATCH: "
            "authorization token invalid"
        )
    if payload.get("status") != "AUTHORIZED":
        raise SensitivityError(
            "HOLD_E5_SENSITIVITY_AUTHORIZATION_BINDING_MISMATCH: "
            "authorization status != AUTHORIZED"
        )
    binding_fields = (
        "phase",
        "harness_sha256",
        "simulator_sha256",
        "generator_sha256",
        "sensitivity_design_sha256",
        "config_sha256",
        "task_count_freeze_sha256",
        "r2_size_record_sha256",
        "power_spec_sha256",
        "preregistration_sha256",
        "environment_lock_sha256",
        "environment",
        "expected_scenario_count",
        "expected_studies_per_scenario",
        "expected_calibration_size",
        "selected_applicable_n",
        "selected_neutral_n",
    )
    mismatches = [
        field
        for field in binding_fields
        if payload.get(field) != expected_binding.get(field)
    ]
    if mismatches:
        raise SensitivityError(
            "HOLD_E5_SENSITIVITY_AUTHORIZATION_BINDING_MISMATCH: "
            + ",".join(mismatches)
        )
    return payload


def run(
    config_path: Path,
    task_count_freeze: dict[str, Any],
    size_record: dict[str, Any],
    expected_binding: dict[str, Any],
    *,
    workers: int = 1,
) -> dict[str, Any]:
    _verify_bindings(task_count_freeze, size_record)
    scenarios, rotations, calibration_size = _load_scenarios(config_path)
    integrity = {
        "phase": "sensitivity",
        "engineering_only": False,
        "scenario_count": len(scenarios),
        "all_terminal": None,
        "config_sha256": expected_binding["config_sha256"],
        "selected_applicable_n": 120,
        "selected_neutral_n": 48,
    }
    if workers <= 1:
        results = [
            run_scenario(scenario, calibration_size=calibration_size, family_offset_rotation=rotation)
            for scenario, rotation in zip(scenarios, rotations)
        ]
    else:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            results = list(
                executor.map(
                    lambda pair: run_scenario(
                        pair[0],
                        calibration_size=calibration_size,
                        family_offset_rotation=pair[1],
                    ),
                    zip(scenarios, rotations),
                )
            )
    integrity["all_terminal"] = all(
        result.get("status") in {"OK", "INFEASIBLE"} for result in results
    )
    return {"results": results, "integrity": integrity}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--task-count-freeze", type=Path, required=True)
    parser.add_argument("--size-record", type=Path, required=True)
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--simulator", type=Path, required=True)
    parser.add_argument("--generator", type=Path, required=True)
    parser.add_argument("--sensitivity-design", type=Path, required=True)
    parser.add_argument("--power-spec", type=Path, required=True)
    parser.add_argument("--preregistration", type=Path, required=True)
    parser.add_argument("--environment-lock", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args(argv)

    task_count_freeze = json.loads(args.task_count_freeze.read_text(encoding="utf-8"))
    size_record = json.loads(args.size_record.read_text(encoding="utf-8"))
    binding = build_run_binding(
        harness_path=args.harness,
        simulator_path=args.simulator,
        generator_path=args.generator,
        sensitivity_design_path=args.sensitivity_design,
        config_path=args.config,
        task_count_freeze_path=args.task_count_freeze,
        size_record_path=args.size_record,
        power_spec_path=args.power_spec,
        preregistration_path=args.preregistration,
        environment_lock_path=args.environment_lock,
    )
    _verify_authorization(args.authorization, binding)
    outcome = run(
        args.config,
        task_count_freeze,
        size_record,
        binding,
        workers=args.workers,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "SENSITIVITY-RESULTS.json").write_text(
        json.dumps(outcome["results"], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "SENSITIVITY-INTEGRITY.json").write_text(
        json.dumps(
            dict(outcome["integrity"], run_binding=binding), indent=2, sort_keys=True
        )
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SensitivityError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)
