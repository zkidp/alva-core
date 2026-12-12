"""Freeze CL-MECH-03 from canonical Git blobs; never calls a provider."""
import hashlib
import json
from pathlib import Path
import subprocess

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
    "studies/wf-02-common-workflow-repair/budget.py",
    "studies/wf-02-tool-result-delivery-repair/workflow.py",
    "studies/cl-mech-02-immediate-post-edit-check/post_edit_check.py",
    "studies/cl-mech-02-immediate-post-edit-check/run_slot.py",
    "studies/cl-mech-03-compact-actionable-projection/CONFIG.json",
    "studies/cl-mech-03-compact-actionable-projection/PROJECT-OUTLINE.txt",
    "studies/cl-mech-03-compact-actionable-projection/PROJECTION.json",
    "studies/cl-mech-03-compact-actionable-projection/ZERO-MODEL-VALIDATION.json",
    "studies/cl-mech-03-compact-actionable-projection/generate_outline.py",
    "studies/cl-mech-03-compact-actionable-projection/post_edit_check.py",
    "studies/cl-mech-03-compact-actionable-projection/run_slot.py",
]


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def main():
    if git("status", "--porcelain").decode():
        raise SystemExit("WORKTREE_NOT_CLEAN")
    head = git("rev-parse", "HEAD").decode().strip()
    bindings = {}
    for path in BOUND:
        data = git("show", f"HEAD:{path}")
        bindings[path] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    config = json.loads(git("show", "HEAD:studies/cl-mech-03-compact-actionable-projection/CONFIG.json"))
    projection = json.loads(git("show", "HEAD:studies/cl-mech-03-compact-actionable-projection/PROJECTION.json"))
    validation = json.loads(git("show", "HEAD:studies/cl-mech-03-compact-actionable-projection/ZERO-MODEL-VALIDATION.json"))
    if config["status"] != "QUALIFIED_READY_FOR_EXECUTION_FREEZE" or validation["status"] != "PASS":
        raise SystemExit("ZERO_MODEL_GATE_NOT_PASS")
    if projection["outline_utf8_bytes"] > 8192 or projection["outline_provider_tokens"] > 2000:
        raise SystemExit("DESIGN_BOUND_EXCEEDED")
    value = {
        "schema": "alva.cl-mech-03.execution-freeze.v1", "status": "FROZEN_READY_FOR_SIX_RUN_EXECUTION",
        "freeze_commit": head, "research_start_commit": config["research_start_commit"],
        "core_commit": config["core_commit"], "application_commit": config["application_commit"],
        "binary_sha256": config["binary_sha256"], "model": config["model"], "reasoning": config["reasoning"],
        "limits": config["limits"], "tool_surface": config["tool_surface"],
        "conditions": config["conditions"], "execution_order": config["execution_order"], "bindings": bindings,
        "paired_earlier_action_rule": "For a task, C1 is earlier only when both first accepted edit request ordinal and provider-reported cumulative tokens before that request are lower than C0; no accepted edit is treated as infinity.",
        "classification_precedence": [
            {"classification": "COMPACT_PROJECTION_EARLIER_ACTION_AND_CLOSURE_SIGNAL", "rule": "C1 is paired-earlier on at least two tasks and improves final compiler check or task correctness on at least one task with no paired closure regression."},
            {"classification": "COMPACT_PROJECTION_EARLIER_ACTION_BUT_NO_CLOSURE_GAIN", "rule": "C1 is paired-earlier on at least two tasks and has no final compiler-check or task-correctness gain."},
            {"classification": "COMPACT_PROJECTION_EARLIER_ACTION_SIGNAL", "rule": "C1 is paired-earlier on at least two tasks but closure effects are mixed."},
            {"classification": "COMPACT_PROJECTION_NO_EARLIER_ACTION_SIGNAL", "rule": "C1 is paired-earlier on zero tasks."},
            {"classification": "MIXED_COMPACT_PROJECTION_EFFECT", "rule": "Every other complete and interpretable six-slot pattern."}
        ],
        "interpretation_boundaries": {"developmental_only": True, "significance_test": False,
            "python_comparison": False, "language_modification": False, "replication": False},
        "model_generation_calls_before_freeze": 0,
        "input_token_counter_calls_before_freeze": validation["input_token_counter_calls"]
    }
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(OUT)


if __name__ == "__main__":
    main()
