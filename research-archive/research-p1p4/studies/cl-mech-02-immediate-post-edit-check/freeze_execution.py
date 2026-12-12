"""Freeze CL-MECH-02 from canonical Git blobs; never calls a model."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("EXECUTION-FREEZE.json")

BOUND = [
    "studies/cl-pilot-01-raw-source/CONFIG.json",
    "studies/cl-pilot-01-raw-source/PREPARATION-FREEZE.json",
    "studies/cl-pilot-01-raw-source/QUALIFICATION.json",
    "studies/cl-pilot-01-raw-source/CROSS-LAYER-VALIDATION.json",
    "studies/cl-pilot-01-raw-source/SLICE-AUDIT.json",
    "studies/cl-pilot-01-raw-source/SYSTEM-PROMPT.txt",
    "studies/cl-pilot-01-raw-source/TASK-W02-1.md",
    "studies/cl-pilot-01-raw-source/TASK-W02-2.md",
    "studies/cl-pilot-01-raw-source/TASK-W02-3.md",
    "studies/cl-pilot-01-raw-source/prepare.py",
    "studies/cl-pilot-01-raw-source/unified_workbench.py",
    "studies/cl-pilot-01-host-repair-01/host_repair.py",
    "studies/cl-pilot-01-host-repair-01/VALIDATION.json",
    "studies/cl-pilot-02-raw-source/CONFIG.json",
    "studies/wf-02-common-workflow-repair/budget.py",
    "studies/wf-02-tool-result-delivery-repair/workflow.py",
    "studies/cl-mech-01-pilot-failure-mechanism-audit/EDIT-REPLAY.json",
    "studies/cl-mech-01-pilot-failure-mechanism-audit/MECHANISM-AUDIT.json",
    "studies/cl-mech-01-pilot-failure-mechanism-audit/VALIDATION.json",
    "studies/cl-mech-02-immediate-post-edit-check/CONFIG.json",
    "studies/cl-mech-02-immediate-post-edit-check/ZERO-MODEL-VALIDATION.json",
    "studies/cl-mech-02-immediate-post-edit-check/post_edit_check.py",
    "studies/cl-mech-02-immediate-post-edit-check/run_slot.py",
]


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def main():
    head = git("rev-parse", "HEAD").decode().strip()
    status = git("status", "--porcelain").decode()
    if status:
        raise SystemExit("WORKTREE_NOT_CLEAN")
    bindings = {}
    for path in BOUND:
        data = git("show", f"HEAD:{path}")
        bindings[path] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    config = json.loads(git("show", "HEAD:studies/cl-mech-02-immediate-post-edit-check/CONFIG.json"))
    validation = json.loads(git("show", "HEAD:studies/cl-mech-02-immediate-post-edit-check/ZERO-MODEL-VALIDATION.json"))
    if config["status"] != "QUALIFIED_FROZEN_READY_FOR_SIX_RUN_EXECUTION":
        raise SystemExit("CONFIG_NOT_READY")
    if validation["status"] != "PASS" or validation["model_generation_calls"] != 0:
        raise SystemExit("ZERO_MODEL_VALIDATION_NOT_PASS")
    payload = {
        "schema": "alva.cl-mech-02.execution-freeze.v1",
        "status": "FROZEN_READY_FOR_SIX_RUN_EXECUTION",
        "freeze_commit": head,
        "research_start_commit": config["research_start_commit"],
        "core_commit": config["core_commit"],
        "application_commit": config["application_commit"],
        "binary_sha256": config["binary_sha256"],
        "model": config["model"],
        "reasoning": config["reasoning"],
        "limits": config["limits"],
        "tool_surface": config["tool_surface"],
        "execution_order": config["execution_order"],
        "conditions": config["conditions"],
        "bindings": bindings,
        "classification_rule": {
            "CHECK_DELIVERY_IMPROVES_CONSTRUCTION_CLOSURE": "At least one of W02-1/W02-2 changes from final check non-PASS in C0 to PASS in C1, neither changes from PASS to non-PASS, and delivered automatic diagnostics are evidenced.",
            "CHECK_DELIVERY_INSUFFICIENT_LATE_ACTION_DOMINATES": "No W02-1/W02-2 final-check gain, delivered automatic diagnostics are evidenced, and both C1 construction tasks first accept an edit at request ordinal >=19 or with <=5 request slots remaining.",
            "CHECK_DELIVERY_NO_CONSTRUCTION_SIGNAL": "Neither C1 construction task has both an accepted edit and an automatic diagnostic evidenced in the next model request.",
            "MIXED_CHECK_DELIVERY_EFFECT": "All other complete, interpretable six-slot outcomes, including mixed gain/regression patterns."
        },
        "interpretation_boundaries": {
            "developmental_only": True,
            "significance_test": False,
            "python_comparison": False,
            "language_change": False,
            "w02_3_behavioral_control": True
        },
        "model_generation_calls_before_freeze": 0,
        "input_token_counter_calls_before_freeze": 0,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(OUT)


if __name__ == "__main__":
    main()
