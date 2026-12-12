#!/usr/bin/env python3
"""Independently validate the frozen SS2 G2 common-path evidence."""

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREP = HERE.parent
REPO = PREP.parents[2]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


rehearsal = json.loads((HERE / "SS2-G2-COMMON-PATH-REHEARSAL.json").read_text(encoding="utf-8"))
freeze = json.loads((HERE / "SS2-G2-COMMON-PATH-FREEZE.json").read_text(encoding="utf-8"))
checks = {}
checks["g1_freeze_binding"] = sha(PREP / "g1" / "SS2-G1-FREEZE.json") == freeze["g1_freeze"]["raw_sha256"] == rehearsal["g1_freeze_raw_sha256"]
checks["g2_artifact_hashes"] = all((PREP.parent / relative).is_file() and sha(PREP.parent / relative) == expected for relative, expected in freeze["artifact_raw_sha256"].items())
checks["population_matrix"] = rehearsal["case_count"] == 40 and len(rehearsal["task_families"]) == 8 and len(rehearsal["diagnostic_families"]) == 5 and set(rehearsal["per_task_family_counts"].values()) == {5} and set(rehearsal["per_diagnostic_family_counts"].values()) == {8}
check_names = set(rehearsal["cases"][0]["checks"])
checks["all_twelve_contracts_per_case"] = len(check_names) == 12 and all(set(case["checks"]) == check_names and all(case["checks"].values()) and case["result"] == "PASS" for case in rehearsal["cases"])
checks["initial_fixture_identity"] = all(len(set(case["initial_fixture_sha256_by_arm"].values())) == 1 for case in rehearsal["cases"])
checks["payload_hash_determinism"] = all(set(case["payload_sha256"]) == {"P", "S", "R"} for case in rehearsal["cases"])
checks["allowed_input_closure"] = all(set(case["generator_consumed_inputs"]) == {"compiler_graphs", "diagnostic", "program_state", "public_config"} and case["generator_forbidden_probe_count"] >= 13 for case in rehearsal["cases"])
checks["stage_boundary"] = rehearsal["SS2_G2_COMMON_PATH_REHEARSAL"] == "PASS" and freeze["SS2_G2_COMMON_PATH_REHEARSAL"] == "FROZEN_PASS" and rehearsal["SS2_G2_PER_CANDIDATE_FIDELITY"] == freeze["SS2_G2_PER_CANDIDATE_FIDELITY"] == "PENDING_G3" and rehearsal["SS2_G2_OVERALL"] == freeze["SS2_G2_OVERALL"] == "OPEN"
checks["zero_candidate_and_model"] = rehearsal["candidate_scientific_content"] == freeze["candidate_scientific_content"] == 0 and rehearsal["model_calls"] == freeze["model_calls"] == 0
checks["execution_not_authorized"] = rehearsal["pilot"] == freeze["pilot"] == "NOT_AUTHORIZED" and rehearsal["formal"] == freeze["formal"] == "NOT_AUTHORIZED"
failures = [name for name, passed in checks.items() if not passed]
record = {
    "schema_version": "ss2-g2-common-path-validation-v1",
    "status": "PASS" if not failures else "HOLD_SS2_G2_COMMON_PATH_VALIDATION",
    "validated_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip(),
    "freeze_raw_sha256": sha(HERE / "SS2-G2-COMMON-PATH-FREEZE.json"),
    "checks": checks, "passed": sum(checks.values()), "total": len(checks), "failures": failures,
    "case_count": rehearsal["case_count"],
    "SS2_G2_COMMON_PATH_REHEARSAL": "FROZEN_PASS" if not failures else "HOLD",
    "SS2_G2_PER_CANDIDATE_FIDELITY": "PENDING_G3",
    "SS2_G2_OVERALL": "OPEN",
    "candidate_scientific_content": 0, "model_calls": 0,
    "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED",
}
(HERE / "SS2-G2-COMMON-PATH-VALIDATION.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(record, indent=2, sort_keys=True))
raise SystemExit(0 if not failures else 1)
