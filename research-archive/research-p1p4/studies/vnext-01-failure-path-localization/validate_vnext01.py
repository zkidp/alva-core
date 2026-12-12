#!/usr/bin/env python3
"""Validate the additive VNext-01 diagnosis without invoking a model."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    result_path = HERE / "VNext-01-FAILURE-LOCALIZATION.json"
    witness_path = HERE / "VNext-01-PATH-WITNESSES.json"
    result = json.loads(result_path.read_text(encoding="utf-8"))
    witness = json.loads(witness_path.read_text(encoding="utf-8"))
    checks = {
        "zero_model_calls": result["model_calls"] == witness["model_calls"] == 0,
        "start_head_bound": result["start_head"] == "8add653f3026ffe24ffdb281888e208368ffa69a",
        "binary_binding_consistent": result["status"] == ("COMPLETE" if result["inputs"]["replay_binary_byte_identical"] else "COMPLETE_WITH_BINARY_BYTE_LIMITATION"),
        "ss2_task_count": result["ss2"]["tasks"] == 96,
        "ss2_nonzero_count": result["ss2"]["nonzero_paired_tasks"] == 22,
        "ss2_all_nonzero_negative": result["ss2"]["nonzero_direction_counts"] == {"negative": 22},
        "ss2_failure_localization": result["ss2"]["R_failed_sessions"] == result["ss2"]["R_failures_with_compiler_pass"] == result["ss2"]["R_failures_with_matched_P_pass"] == result["ss2"]["R_failures_with_matched_S_pass"] == result["ss2"]["R_failures_with_identical_matched_P_S_hash"] == 49,
        "ss2_behavior_only": result["ss2"]["R_failure_predicate_sets"] == {"BEHAVIOR": 49},
        "ss3_task_count": result["ss3"]["tasks"] == 72,
        "ss3_nonzero_count": result["ss3"]["nonzero_paired_tasks"] == 18,
        "ss3_recovery_accounting": result["ss3"]["A_states_entering_recovery"] == result["ss3"]["A_recovery_successes"] == result["ss3"]["A_recovery_states_with_compiler_pass"] == 214,
        "ss3_recovery_outcomes": result["ss3"]["recovery_to_final_cross_tab"] == {"RECOVERY_SUCCESS->FINAL_CORRECT": 139, "RECOVERY_SUCCESS->FINAL_INCORRECT": 75},
        "witness_candidate_count": len(witness["witnesses"]) == 18,
        "direct_search_exhausted": sum(x["direct_final_file_permutations_exhausted"] for x in witness["witnesses"]) == 36,
        "no_direct_final_file_order_reached_tstar": all(x["direct_final_file_permutations_reaching_tstar"] == 0 for x in witness["witnesses"]),
        "all_compatibility_bridges_reached_tstar": all(x["compatibility_bridge"]["all_steps_accepted"] and x["compatibility_bridge"]["reached_tstar"] for x in witness["witnesses"]),
        "all_bridge_steps_compiler_pass": all(event["check_status"] == "PASS" for x in witness["witnesses"] for event in x["compatibility_bridge"]["events"]),
    }
    validation = {
        "schema_version": "alva-vnext-01-validation-v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "model_calls": 0,
        "artifact_sha256": {
            "VNext-01-FAILURE-LOCALIZATION.json": sha(result_path),
            "VNext-01-PATH-WITNESSES.json": sha(witness_path),
            "analyze_vnext01.py": sha(HERE / "analyze_vnext01.py"),
            "README.md": sha(HERE / "README.md"),
            "VNext-01-FAILURE-LOCALIZATION.md": sha(HERE / "VNext-01-FAILURE-LOCALIZATION.md"),
        },
    }
    (HERE / "VNext-01-VALIDATION.json").write_text(json.dumps(validation, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "checks": len(checks), "passed": sum(checks.values()), "model_calls": 0}, sort_keys=True))
    return 0 if validation["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
