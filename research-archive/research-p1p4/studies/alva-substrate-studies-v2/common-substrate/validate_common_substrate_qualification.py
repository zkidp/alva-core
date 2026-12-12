#!/usr/bin/env python3
"""Validate the frozen Run-02 cross-study qualification result."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


RESULT_SHA = "893affd1a22d612444eeab78e9d5253c44c60219613b5e2c3fefb3e3c43c1bea"
BINARY_SHA = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.result.read_text(encoding="utf-8"))
    ss2 = data["replays"]["SS2_G1_G2"]
    ss3 = data["replays"]["SS3_M1_M12"]
    ss1 = data["replays"]["SS1_V2_TRANSACTIONAL_TEXT_COMMON_PATH"]
    failing_ss3 = sorted(gate for gate, row in ss3["gates"].items() if row["status"] != "PASS")
    checks = {
        "result_raw_sha256": sha(args.result) == RESULT_SHA,
        "identity_gate_pass": data["identity_gate"]["status"] == "PASS",
        "one_exact_binary": data["identity_gate"]["binary_sha256"] == BINARY_SHA,
        "ss2_pass_40_cases": ss2["status"] == "PASS" and ss2["case_count"] == 40,
        "ss1_v2_pass_8_cases": ss1["status"] == "PASS" and ss1["case_count"] == 8,
        "ss3_exactly_m4_m5_hold": ss3["status"] == "FAIL" and failing_ss3 == ["M4", "M5"],
        "ss3_other_ten_pass": ss3["gate_counts"] == {"PASS": 10, "FAIL": 2},
        "overall_hold": data["status"] == "HOLD" and data["disposition"] == "HOLD_COMMON_SUBSTRATE_QUALIFICATION",
        "no_historical_overwrite": data["historical_frozen_artifacts_modified"] is False,
        "no_candidate_content": data["candidate_scientific_content"] == 0,
        "zero_model_calls": data["model_calls"] == 0 and all(row["model_calls"] == 0 for row in data["replays"].values()),
        "pilot_not_started": data["pilot_started"] is False,
        "formal_not_authorized": data["formal_execution_authorized"] is False,
    }
    passed = all(checks.values())
    report = {
        "schema_version": "alva-substrate-v2-common-qualification-validation-v1",
        "status": "VALIDATED_HOLD" if passed else "VALIDATION_FAILURE",
        "checks": checks,
        "failure_count": sum(value is not True for value in checks.values()),
        "operative_hold": "HOLD_SS3_M5_CRASH_FAILPOINT_UNAVAILABLE_IN_CANONICAL_BINARY" if passed else "HOLD_VALIDATION_FAILURE",
        "claim_boundary": "SS1-V2 and SS2 common paths qualify on the canonical binary. The frozen SS3 runner records M4 and M5 as failed because both consume one combined focused-test return code; an isolated strict-stale replay passes, while crash failpoint exit fails. Cross-study qualification remains open on M5.",
        "model_calls": 0,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
