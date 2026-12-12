#!/usr/bin/env python3
"""P0-21: Amendment-01 execution preflight.

Verifies the amendment freeze binding and the frozen simulator input chain
before any extension OC execution. Never modifies power_simulation.py or any
frozen artifact; the actual simulation is invoked separately and unchanged.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Sequence


class PreflightError(RuntimeError):
    pass


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _require_equal(field: str, expected: str, actual: str) -> None:
    if expected != actual:
        raise PreflightError(
            f"HOLD_E5_AM01_PREFLIGHT: {field} mismatch "
            f"freeze={expected} actual={actual}"
        )


def run(
    freeze: dict[str, Any],
    *,
    amendment_md: Path,
    base_selector: Path,
    amendment_selector: Path,
    grid01_config: Path,
    grid01_results: Path,
    r2_size_record: Path,
    r2_size_results: Path,
    extension_config: Path,
    power_simulation: Path,
    power_spec: Path,
    preregistration: Path,
    environment_lock: Path,
) -> dict[str, Any]:
    checks: dict[str, bool] = {}

    def check(name: str, fn) -> None:
        try:
            fn()
            checks[name] = True
        except PreflightError:
            raise

    def c(name: str, expected: str, actual: str) -> None:
        _require_equal(name, expected, actual)

    c("amendment_sha256", freeze["amendment_sha256"], _sha256_file(amendment_md))
    c("base_selector_sha256", freeze["base_selector_sha256"], _sha256_file(base_selector))
    c(
        "amendment_selector_sha256",
        freeze["amendment_selector_sha256"],
        _sha256_file(amendment_selector),
    )
    c("grid01_config_sha256", freeze["grid01_config_sha256"], _sha256_file(grid01_config))
    c("grid01_results_sha256", freeze["grid01_results_sha256"], _sha256_file(grid01_results))
    c("r2_size_record_sha256", freeze["r2_size_record_sha256"], _sha256_file(r2_size_record))
    c("r2_size_results_sha256", freeze["r2_size_results_sha256"], _sha256_file(r2_size_results))
    c("extension_config_sha256", freeze["extension_config_sha256"], _sha256_file(extension_config))
    c(
        "power_simulation_sha256",
        freeze["power_simulation_sha256"],
        _sha256_file(power_simulation),
    )
    c("power_spec_sha256", freeze["power_spec_sha256"], _sha256_file(power_spec))
    c(
        "preregistration_sha256",
        freeze["preregistration_sha256"],
        _sha256_file(preregistration),
    )
    c(
        "environment_lock_sha256",
        freeze["environment_lock_sha256"],
        _sha256_file(environment_lock),
    )

    ext_payload = json.loads(extension_config.read_text(encoding="utf-8"))
    ext_ids = [s["scenario_id"] for s in ext_payload["scenarios"]]
    if ext_payload["phase"] != "operating_characteristics":
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: extension phase != operating_characteristics")
    if ext_payload.get("calibration_size") != freeze["expected_calibration_size"]:
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: extension calibration mismatch")
    if len(ext_ids) != freeze["expected_extension_scenario_count"]:
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: extension scenario count mismatch")
    if len(set(ext_ids)) != len(ext_ids):
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: extension scenario IDs not unique")
    if any(s["studies"] != freeze["expected_studies_per_scenario"] for s in ext_payload["scenarios"]):
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: extension studies mismatch")

    grid01_payload = json.loads(grid01_config.read_text(encoding="utf-8"))
    grid01_ids = {s["scenario_id"] for s in grid01_payload["scenarios"]}
    overlap = set(ext_ids) & grid01_ids
    if overlap:
        raise PreflightError(
            f"HOLD_E5_AM01_PREFLIGHT: extension overlaps Grid-01 ({len(overlap)} ids)"
        )

    r2 = json.loads(r2_size_record.read_text(encoding="utf-8"))
    if r2.get("status") != "PASS":
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: R2 size record not PASS")
    if r2.get("observed_scenario_count") != 594:
        raise PreflightError("HOLD_E5_AM01_PREFLIGHT: R2 size record observed != 594")

    return {
        "status": "PASS",
        "checks": checks,
        "amendment_sha256": freeze["amendment_sha256"],
        "extension_config_sha256": freeze["extension_config_sha256"],
        "expected_extension_scenario_count": len(ext_ids),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze-record", type=Path, required=True)
    parser.add_argument("--amendment-md", type=Path, required=True)
    parser.add_argument("--base-selector", type=Path, required=True)
    parser.add_argument("--amendment-selector", type=Path, required=True)
    parser.add_argument("--grid01-config", type=Path, required=True)
    parser.add_argument("--grid01-results", type=Path, required=True)
    parser.add_argument("--r2-size-record", type=Path, required=True)
    parser.add_argument("--r2-size-results", type=Path, required=True)
    parser.add_argument("--extension-config", type=Path, required=True)
    parser.add_argument("--power-simulation", type=Path, required=True)
    parser.add_argument("--power-spec", type=Path, required=True)
    parser.add_argument("--preregistration", type=Path, required=True)
    parser.add_argument("--environment-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    freeze = json.loads(args.freeze_record.read_text(encoding="utf-8"))
    result = run(
        freeze,
        amendment_md=args.amendment_md,
        base_selector=args.base_selector,
        amendment_selector=args.amendment_selector,
        grid01_config=args.grid01_config,
        grid01_results=args.grid01_results,
        r2_size_record=args.r2_size_record,
        r2_size_results=args.r2_size_results,
        extension_config=args.extension_config,
        power_simulation=args.power_simulation,
        power_spec=args.power_spec,
        preregistration=args.preregistration,
        environment_lock=args.environment_lock,
    )
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PreflightError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)
