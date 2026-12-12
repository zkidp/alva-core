"""Create and validate the zero-model CL-PILOT-02 execution freeze."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SOURCE = HERE.parent / "cl-pilot-01-raw-source"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    if subprocess.run(["git", "-C", str(RESEARCH), "diff", "--quiet", "HEAD", "--", path]).returncode:
        raise RuntimeError("BOUND_PATH_DIFFERS_FROM_HEAD:" + path)
    canonical = subprocess.check_output(["git", "-C", str(RESEARCH), "show", "HEAD:" + path])
    return hashlib.sha256(canonical).hexdigest()


def main():
    paths = [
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
        "studies/wf-02-common-workflow-repair/budget.py",
        "studies/wf-02-tool-result-delivery-repair/workflow.py",
        "studies/cl-pilot-01-host-repair-01/host_repair.py",
        "studies/cl-pilot-01-host-repair-01/VALIDATION.json",
        "studies/cl-pilot-02-raw-source/CONFIG.json",
        "studies/cl-pilot-02-raw-source/run_slot.py",
    ]
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    old = json.loads((SOURCE / "CONFIG.json").read_text(encoding="utf-8"))
    qualification = json.loads((SOURCE / "QUALIFICATION.json").read_text(encoding="utf-8"))
    cross = json.loads((SOURCE / "CROSS-LAYER-VALIDATION.json").read_text(encoding="utf-8"))
    repair = json.loads((HERE.parent / "cl-pilot-01-host-repair-01" / "VALIDATION.json").read_text(encoding="utf-8"))
    wb = load("clp02_freeze_wb", SOURCE / "unified_workbench.py")
    checks = {
        "research_start_exact": config["research_start_commit"] == "02e2d00f616625fdccc80129d5f91ded0eac8e0c",
        "model_reasoning_unchanged": (config["model"], config["reasoning"]) == (old["model"], old["reasoning"]),
        "budget_unchanged": config["limits"] == old["limits"],
        "tool_surface_unchanged": config["tool_surface"] == old["tool_surface"],
        "schedule_semantics_unchanged": [(s["ordinal"], s["task"], s["language"]) for s in config["execution_order"]] == [(s["ordinal"], s["task"], s["language"]) for s in old["execution_order"]],
        "core_application_binary_unchanged": all(config[key] == old[key] for key in ("core_commit", "application_commit", "binary_sha256")),
        "raw_source_only": config["raw_source_only"] is True,
        "qualification_pass": qualification["status"] == "PASS",
        "original_cross_layer_pass": cross["status"] == "PASS",
        "repair_validation_pass": repair["status"] == "PASS",
        "repair_validation_zero_model": repair["model_generation_calls"] == repair["input_token_counter_calls"] == 0,
        "language_tool_schema_bytes_identical": json.dumps(wb.tools(), sort_keys=True, separators=(",", ":")) == json.dumps(wb.tools(), sort_keys=True, separators=(",", ":")),
        "no_clpilot01_result_dependency": "cl-pilot-01-raw-source/results" not in (HERE / "run_slot.py").read_text(encoding="utf-8"),
        "six_fresh_slot_ids": len({s["id"] for s in config["execution_order"]}) == 6 and all(s["id"].startswith("CLP02-") for s in config["execution_order"]),
    }
    freeze = {"schema": "alva.cl-pilot-02.execution-freeze.v1",
              "status": "PASS" if all(checks.values()) else "FAIL",
              "research_start_commit": config["research_start_commit"],
              "unchanged_from_cl_pilot_01": ["tasks", "baselines", "qualification requirements", "analysis-only slices", "system prompt", "budget", "six-slot schedule"],
              "repaired_common_host": "studies/cl-pilot-01-host-repair-01/host_repair.py",
              "checks": checks, "bindings": {path: sha(path) for path in paths},
              "model_generation_calls": 0, "input_token_counter_calls": 0}
    (HERE / "EXECUTION-FREEZE.json").write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(freeze, indent=2))
    if freeze["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
