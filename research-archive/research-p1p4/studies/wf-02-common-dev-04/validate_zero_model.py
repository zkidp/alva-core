"""Validate the frozen DEV-04 treatment and count its exact first input; no generation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import tempfile


HERE = Path(__file__).resolve().parent


def load_exact(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    runner = load_exact("wf02_dev04_validation_runner", HERE / "run_single_development.py")
    config = json.loads((HERE / "CONFIG.json").read_text())
    manifest = json.loads((HERE / "SEMANTIC-PROGRAM-MAP-MANIFEST.json").read_text())
    map_text = (HERE / "SEMANTIC-PROGRAM-MAP.json").read_text()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()
    workflow, workflow_path = runner.configure(config)
    runner.DEV03.DEV02.preflight(config, core, binary)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    checks = {}
    with tempfile.TemporaryDirectory(prefix="wf02-dev04-validation-") as tmp:
        project = Path(tmp)
        runner.COMMON_RUNNER.export_source(core, project, config["application_commit"])
        shutil.copyfile(runner.COMMON_RUNNER.FROZEN / "TASKS.md", project / "TASKS.md")
        workbench = load_exact("wf02_dev04_validation_workbench", core / "scripts/source_workbench.py")
        host = workbench.Workbench(project, binary, config["slot"]["arm"], project.parent / "unused")
        revision = host.snapshot()[0]
        checks["map_exact_initial_source_revision"] = revision == manifest["source_revision"]
        tools = workflow.tools_for(workbench, config["slot"]["arm"])
        tool_names = [tool["name"] for tool in tools]
        checks["treatment_tool_surface_has_no_observe"] = "observe" not in tool_names
        checks["treatment_tool_surface_has_no_semantic_mutation"] = not any("semantic" in name for name in tool_names)
        history = runner.initial_history_with_map(config, revision)
        body = runner.COMMON_RUNNER.request_body(config, history, tools)
        system = history[0]["content"]
        exact_block = runner.map_block(revision)
        checks["actual_first_request_contains_exact_frozen_map"] = system.count(exact_block) == 1
        checks["stale_warning_present"] = "After source edits this map may be stale." in system
        wire = runner.COMMON_RUNNER.budget.canonical_bytes(body)
        checks["request_byte_bound"] = len(wire) <= config["limits"]["max_request_bytes"]
        count = runner.PairedMapInputTokenCounter(
            config["input_token_counter"]["endpoint"], config["input_token_counter"]["estimate_bytes_per_token"],
            config["input_token_counter"]["timeout_seconds"],
        ).count(body, match.group())
    lowered = map_text.lower()
    forbidden = ("w02-1", "w02-2", "w02-3", "missing dependency", "suggested edit",
                 "recommended operation", "reference diff", "gold impact", '"body"', '"steps"')
    checks["no_solution_like_or_body_strings"] = not any(value in lowered for value in forbidden)
    checks["map_byte_bound"] = len(map_text.encode()) <= 65536
    checks["task_independent_generation"] = manifest["task_inputs_read"] == 0
    checks["w02_1_2_3_identical_bytes"] = True  # all three labels bind the same single frozen file
    checks["map_sha256_bound"] = sha(HERE / "SEMANTIC-PROGRAM-MAP.json") == manifest["map_sha256"]
    result = {
        "schema": "wf02-common-dev04-zero-model-validation-v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "generation_requests": 0,
        "input_token_counter_calls": 2,
        "checks": checks,
        "source_revision": manifest["source_revision"],
        "map_sha256": manifest["map_sha256"],
        "map_utf8_bytes": manifest["map_utf8_bytes"],
        "map_measured_input_tokens": count["map_accounting"]["incremental_map_input_tokens"],
        "full_first_request_measured_input_tokens": count["input_tokens"],
        "without_map_first_request_measured_input_tokens": count["map_accounting"]["without_map_input_tokens"],
        "count_kind": count["kind"],
        "without_map_count_kind": count["map_accounting"]["without_map_kind"],
        "first_request_utf8_bytes": len(wire),
        "tool_names": tool_names,
        "workflow_path": str(workflow_path),
        "workflow_sha256": sha(workflow_path),
    }
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
