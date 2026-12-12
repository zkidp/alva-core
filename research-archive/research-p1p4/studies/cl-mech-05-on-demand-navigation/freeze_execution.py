"""Freeze exact CL-MECH-05 inputs after zero-model qualification."""
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    # Bind Git-canonical text bytes so a Windows preparation checkout and the
    # Linux execution checkout verify the same committed inputs.
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def main():
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    validation = json.loads((HERE / "ZERO-MODEL-VALIDATION.json").read_text(encoding="utf-8"))
    if validation["status"] != "PASS" or validation["model_generation_calls"] != 0:
        raise SystemExit("ZERO_MODEL_GATE_NOT_PASS")
    paths = [
        HERE / "CONFIG.json", HERE / "NAVIGATION-SEED.txt", HERE / "NAVIGATION-SPEC.json",
        HERE / "ZERO-MODEL-VALIDATION.json", HERE / "navigator.py", HERE / "run_slot.py",
        HERE / "validate_zero_model.py",
        HERE.parent / "cl-mech-02-immediate-post-edit-check" / "run_slot.py",
        HERE.parent / "cl-mech-02-immediate-post-edit-check" / "post_edit_check.py",
        HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py",
        HERE.parent / "wf-02-common-workflow-repair" / "budget.py",
        HERE.parent / "cl-pilot-01-raw-source" / "prepare.py",
        HERE.parent / "cl-pilot-01-raw-source" / "unified_workbench.py",
        HERE.parent / "cl-pilot-01-raw-source" / "SYSTEM-PROMPT.txt",
        HERE.parent / "cl-pilot-01-raw-source" / "TASK-W02-1.md",
        HERE.parent / "cl-pilot-01-raw-source" / "TASK-W02-2.md",
        HERE.parent / "cl-pilot-01-raw-source" / "TASK-W02-3.md",
        HERE.parent / "cl-pilot-01-raw-source" / "SLICE-AUDIT.json",
        HERE.parent / "cl-pilot-01-host-repair-01" / "host_repair.py",
    ]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise SystemExit("MISSING_BINDINGS:" + ",".join(missing))
    freeze = {
        "schema": "alva.cl-mech-05.execution-freeze.v1",
        "status": "FROZEN_BEFORE_FIRST_GENERATION_REQUEST",
        "research_start_commit": config["research_start_commit"],
        "core_commit": config["core_commit"],
        "application_commit": config["application_commit"],
        "binary_sha256": config["binary_sha256"],
        "model": config["model"], "reasoning": config["reasoning"],
        "limits": config["limits"], "conditions": config["conditions"],
        "execution_order": config["execution_order"],
        "zero_model_generation_calls": 0,
        "zero_model_input_token_counter_calls": validation["input_token_counter_calls"],
        "bindings": {path.relative_to(ROOT).as_posix(): digest(path) for path in paths},
        "prohibitions": ["STATIC_PROJECTION", "TASK_DERIVED_NAVIGATION", "RETRY", "REPLACEMENT", "EXTRA_RUN"],
    }
    target = HERE / "EXECUTION-FREEZE.json"
    target.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS", "path": str(target), "bindings": len(paths)}, sort_keys=True))


if __name__ == "__main__":
    main()
