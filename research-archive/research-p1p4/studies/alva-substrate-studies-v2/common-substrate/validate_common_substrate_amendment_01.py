#!/usr/bin/env python3
"""Validate Amendment-01 SS3 evidence and close the common substrate."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HASHES = {
    "run02": "893affd1a22d612444eeab78e9d5253c44c60219613b5e2c3fefb3e3c43c1bea",
    "m5": "09c320bffc71c803f2dacb649389968e72704f19d837359c7c70a8dee61026d1",
    "ss3": "e8df64759724dd92feeedb8598b4afe7bbf7091e4c0a501d9b7916f047e8c2a4",
}
BINARY = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run02_path = args.root / "COMMON-SUBSTRATE-QUALIFICATION-RUN-02.json"
    m5_path = args.root / "EXTERNAL-M5-PREFLIGHT.json"
    ss3_path = args.root / "SS3-M1-M12-AMENDMENT-01-RESULT.json"
    run02, m5, ss3 = (json.loads(path.read_text(encoding="utf-8")) for path in (run02_path, m5_path, ss3_path))
    ss2 = run02["replays"]["SS2_G1_G2"]
    ss1 = run02["replays"]["SS1_V2_TRANSACTIONAL_TEXT_COMMON_PATH"]
    checks = {
        "run02_hash_preserved": sha(run02_path) == HASHES["run02"],
        "m5_hash": sha(m5_path) == HASHES["m5"],
        "ss3_hash": sha(ss3_path) == HASHES["ss3"],
        "canonical_binary": run02["identity_gate"]["binary_sha256"] == BINARY
            and ss3["gates"]["M1"]["amendment_01_identity"]["binary"] == BINARY,
        "ss2_frozen_pass_40": ss2["status"] == "PASS" and ss2["case_count"] == 40,
        "ss1_frozen_pass_8": ss1["status"] == "PASS" and ss1["case_count"] == 8,
        "disabled_control_equivalent": m5["status"] == "PASS" and m5["no_injection_control"]["normal_equals_disabled"] is True,
        "four_boundaries": [row["boundary"] for row in m5["cases"]] == [
            "after_generation_fsync", "after_generation_replace", "after_current_fsync", "after_current_replace"],
        "four_exit_86": all(row["process_exit_code"] == 86 and not row["timed_out"] for row in m5["cases"]),
        "four_markers_exact": all(row["marker"] == row["boundary"] for row in m5["cases"]),
        "old_or_new_only": all(row["state"] in ("OLD", "NEW") for row in m5["cases"]),
        "checks_and_metadata": all(row["project_check_returncode"] == 0 and row["metadata_consistent"] for row in m5["cases"]),
        "ss3_12_of_12": ss3["status"] == "PASS" and ss3["gate_counts"] == {"PASS": 12, "FAIL": 0},
        "m4_separate_pass": ss3["gates"]["M4"]["status"] == "PASS",
        "m5_separate_pass": ss3["gates"]["M5"]["status"] == "PASS",
        "core_unmodified": ss3["core_modified"] is False and ss3["canonical_binary_unchanged"] is True,
        "zero_model_calls": run02["model_calls"] == 0 and m5["model_calls"] == 0 and ss3["model_calls"] == 0,
        "zero_candidate_content": run02["candidate_scientific_content"] == 0 and ss3["candidate_content"] == 0,
        "pilot_formal_closed": ss3["pilot_started"] is False and ss3["formal_execution_authorized"] is False,
    }
    passed = all(checks.values())
    report = {
        "schema_version": "alva-substrate-v2-common-qualification-amendment-01-validation-v1",
        "status": "FROZEN_PASS" if passed else "HOLD",
        "checks": checks,
        "failure_count": sum(value is not True for value in checks.values()),
        "common_substrate": "FROZEN_PASS" if passed else "HOLD_COMMON_SUBSTRATE_EXTERNAL_CRASH_INJECTION_NOT_QUALIFIED",
        "reused_without_rerun": {"SS2_G1_G2": "PASS_40_OF_40", "SS1_V2": "PASS_8_OF_8"},
        "new_evidence": {"SS3_M1_M12": "PASS_12_OF_12" if passed else "HOLD"},
        "model_calls": 0,
        "candidate_content": 0,
        "pilot": "NOT_AUTHORIZED",
        "formal": "NOT_AUTHORIZED",
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
