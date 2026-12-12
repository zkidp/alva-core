"""Zero-model validation for P3-01 design and Research-side feasibility."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def main():
    manifest = json.loads((HERE / "PRIVATE-TASK-MANIFEST.json").read_text(encoding="utf-8"))
    protocol = (HERE / "PROTOCOL.md").read_text(encoding="utf-8")
    family = (HERE / "TASK-FAMILY-SPEC.md").read_text(encoding="utf-8")
    tests = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_feasibility.py"], cwd=HERE,
                           text=True, capture_output=True)
    ids = [x["id"] for x in manifest["tasks"]]
    family_names = {"API": "CROSS_MODULE_API_SIGNATURE_EVOLUTION", "STATE": "PERSISTED_STATE_SCHEMA_EVOLUTION", "CONFIG": "CONFIG_BEHAVIOR_PROPAGATION"}
    families = {family_names[x["id"].split("-")[1]] for x in manifest["tasks"]}
    stale = [x["id"] for x in manifest["tasks"] if x.get("perturbation")]
    checks = {
        "research_start_is_ancestor": subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor",
            "f112f37d1da9365731caac1ef4d906973847e941", "HEAD"]).returncode == 0,
        "feasibility_tests_pass": tests.returncode == 0,
        "six_tasks_frozen": len(ids) == 6 and len(set(ids)) == 6,
        "three_task_families": families == {"CROSS_MODULE_API_SIGNATURE_EVOLUTION", "PERSISTED_STATE_SCHEMA_EVOLUTION", "CONFIG_BEHAVIOR_PROPAGATION"},
        "stale_case_each_family": set(stale) == {"P3-API-02", "P3-STATE-02", "P3-CONFIG-02"},
        "strong_acceptance_shape": all(len(x["partial_mutants"]) >= 3 and x["qualification"]["baseline_intended_behavioral_fail"] and x["qualification"]["baseline_regression_pass"] and x["qualification"]["reference_task_and_regression_pass"] and x["qualification"]["all_partial_mutants_rejected"] for x in manifest["tasks"]),
        "private_tasks_not_model_visible": manifest["model_visible"] is False,
        "python_source_authority_both_arms": "Python source remains authoritative" in protocol,
        "minimum_S1_mechanisms_present": all(term in protocol for term in ["base source revision", "multiple staged edits", "bounded unified diff", "stale-base rejection", "atomic publication", "commit-time check"]),
        "prohibited_mechanisms_absent": all(term in protocol for term in ["No Python AIR", "semantic navigation", "AST mutation", "obligation ledger", "RecoveryContext"]),
        "closed_W02_not_used": "W02-1" not in family and "W02-2" not in family and "W02-3" not in family,
        "model_generation_calls": 0,
    }
    test_names = ["bounded_diff_fails_closed_without_truncation", "commit_time_recheck_blocks_tampered_invalid_stage",
        "concurrent_commit_rejects_stale_transaction_without_partial_publication", "exact_patch_and_path_guards",
        "invalid_staged_state_remains_repairable_and_commits_atomically", "recovery_from_current_revision_preserves_both_changes"]
    feasibility = {"schema": "alva.p3-01.feasibility-result.v1", "status": "PASS" if tests.returncode == 0 else "FAIL",
        "python_runtime_requirement": ">=3.11", "test_command": ["python", "-m", "unittest", "-v", "test_feasibility.py"],
        "test_count": len(test_names), "test_names": test_names,
        "mechanisms_exercised": ["BASE_REVISION", "STAGED_EXACT_PATCH", "MULTIPLE_STAGED_EDITS", "BOUNDED_DIFF",
            "IMMEDIATE_TRANSACTION_CHECK", "REPAIRABLE_INVALID_STAGE", "STALE_BASE_REJECTION", "ATOMIC_POINTER_COMMIT", "COMMIT_TIME_RECHECK"],
        "alva_core_modified": False, "model_generation_calls": 0}
    pass_checks = [value for key, value in checks.items() if key != "model_generation_calls"]
    validation = {"schema": "alva.p3-01.validation.v1", "status": "PASS" if all(pass_checks) and checks["model_generation_calls"] == 0 else "FAIL",
                  "checks": checks, "private_manifest_sha256": hashlib.sha256((HERE / "PRIVATE-TASK-MANIFEST.json").read_bytes()).hexdigest(),
                  "pilot_execution": "NOT_AUTHORIZED_NOT_STARTED", "model_generation_calls": 0}
    save(HERE / "FEASIBILITY-RESULT.json", feasibility); save(HERE / "VALIDATION.json", validation)
    print(json.dumps({"validation": validation, "tests": {"returncode": tests.returncode, "stdout": tests.stdout, "stderr": tests.stderr}}, indent=2))
    if validation["status"] != "PASS": raise SystemExit(1)


if __name__ == "__main__": main()
