"""Zero-model qualification, slice counting, and cross-layer validation."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


WB = load("clpilot_workbench", HERE / "unified_workbench.py")
CL00 = load("clpilot_cl00", HERE.parent / "cl-00-cross-language-representation-audit" / "audit.py")
DRAIN = load("clpilot_drain", HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py")
ALVA_SANDBOX = load("clpilot_alva_sandbox", HERE.parent / "wf-02-source-observation" / "sandbox.py")
PY_RUNNER = load("clpilot_py_runner", HERE.parent / "wf-py-01-python-calibration" / "run_calibration.py")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def export_alva(core, destination, commit, task):
    for path in ("alva.toml", "src/engine.alva", "src/fs.alva", "src/main.alva", "src/model.alva", "src/store.alva"):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(subprocess.check_output(["git", "-C", str(core), "show", f"{commit}:examples/build_system/{path}"]))
    shutil.copyfile(HERE / f"TASK-{task}.md", destination / "TASK.md")


def export_python(destination, task):
    shutil.copytree(RESEARCH / "studies/wf-py-02-dehinted-calibration/fixture", destination)
    shutil.copyfile(HERE / f"TASK-{task}.md", destination / "TASK.md")
    (destination / "pybuildsys").chmod(0o755)


def trusted(core, destination, commit):
    destination.mkdir()
    shutil.copyfile(RESEARCH / "studies/wf-02-source-observation/acceptance.py", destination / "acceptance.py")
    for name in ("build_cases.py", "config_cases.py"):
        (destination / name).write_bytes(subprocess.check_output(
            ["git", "-C", str(core), "show", f"{commit}:examples/build_system/tests/{name}"]))


def comments_and_docstrings(language, project):
    values = []
    if language == "Python":
        for path in sorted(project.rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    body = getattr(node, "body", [])
                    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                        values.append(ast.get_source_segment(text, body[0]) or "")
            values.extend(line[line.index("#"):] for line in text.splitlines() if "#" in line)
    else:
        for path in sorted((project / "src").glob("*.alva")):
            values.extend(line[line.index(";;"):] for line in path.read_text(encoding="utf-8").splitlines() if ";;" in line)
    return "\n".join(values)


def suite_status(suite):
    return {key: row.get("status", "PASS" if row and row.get("returncode") == 0 else "FAIL")
            for key, row in suite.items() if key in {"task", "B1_B11", "C1_C11"}}


def make_host(language, project, trusted_dir, task, binary, root):
    if language == "ALVA":
        isolation = ALVA_SANDBOX.Sandbox(project, binary, [root / "build", root / "test-build"], trusted_dir, root / "cargo")
    else:
        isolation = PY_RUNNER.PythonSandbox(project, trusted_dir, root / "test-output")
    host = WB.Workbench(language, project, trusted_dir, task, binary=binary,
                        output=root / "test-build", launcher=isolation.wrap)
    return host


def cross_layer(host, language):
    initial = host.handle({"tool": "revision"})
    revision = initial["source_revision"]
    source = "src/main.alva" if language == "ALVA" else "pybuild/__init__.py"
    nonempty = host.handle({"tool": "search", "revision": revision, "text": "(fn " if language == "ALVA" else "import"})
    empty = host.handle({"tool": "search", "revision": revision, "text": "CLP_NEVER_PRESENT_7E29"})
    read = host.handle({"tool": "read", "revision": revision, "path": source, "start_line": 1, "line_count": 10})
    original = host.snapshot()[1][source].decode("utf-8")
    marker = "\n  ;; CL-PILOT reversible validation\n" if language == "ALVA" else "\n# CL-PILOT reversible validation\n"
    edit = host.handle({"tool": "edit", "revision": revision, "path": source, "old": original, "new": original + marker})
    stale = host.handle({"tool": "edit", "revision": revision, "path": source, "old": original, "new": original})
    reverse = host.handle({"tool": "edit", "revision": edit["source_revision"], "path": source, "old": original + marker, "new": original})
    check = host.handle({"tool": "check", "revision": reverse["source_revision"]})
    test = host.handle({"tool": "test", "revision": reverse["source_revision"]})
    calls = []
    def dispatch(name, arguments):
        calls.append(name)
        return host.handle({"tool": name, **arguments}), None
    complete_response = {"status": "completed", "output": [{"type": "function_call", "name": "revision", "arguments": "{}", "call_id": "complete-1"}]}
    complete = DRAIN.drain_completed_response(complete_response, dispatch, set())
    incomplete = DRAIN.drain_completed_response({**complete_response, "status": "incomplete"}, dispatch, set())
    duplicate = DRAIN.drain_completed_response(complete_response, dispatch, {"complete-1"})
    gated = DRAIN.drain_completed_response(complete_response, dispatch, set(), lambda: "TOOL_CAP")
    status = suite_status(test["result"])
    checks = {
        "tool_schema_exact": [item["name"] for item in WB.tools()] == ["revision", "read", "search", "edit", "check", "test", "finish"],
        "revision": initial.get("ok") is True,
        "search_nonempty": nonempty.get("ok") is True and bool(nonempty.get("result")),
        "search_empty": empty.get("ok") is True and empty.get("result") == [],
        "read": read.get("ok") is True and isinstance(read.get("result", {}).get("text"), str),
        "reversible_edit": edit.get("ok") is True and reverse.get("ok") is True and reverse["source_revision"] == revision,
        "stale_edit_rejection": stale.get("ok") is False and stale.get("result", {}).get("error") == "STALE_SOURCE_REVISION",
        "check": check.get("ok") is True and check.get("result", {}).get("returncode") == 0,
        "test": test.get("ok") is True and status["task"] == "FAIL" and status["B1_B11"] == "PASS" and status["C1_C11"] == "PASS",
        "completed_only_drain": len(complete["records"]) == 1 and complete["stop"] is None,
        "incomplete_not_dispatched": not incomplete["records"] and incomplete["stop"] == "MODEL_RESPONSE_INCOMPLETE",
        "duplicate_gate": not duplicate["records"] and duplicate["stop"] == "DUPLICATE_OR_MISSING_CALL_ID_HOLD",
        "resource_gate": not gated["records"] and gated["stop"] == "TOOL_CAP",
    }
    return {"status": "PASS" if all(checks.values()) else "FAIL", "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    core, binary, output = Path(args.core).resolve(), Path(args.binary).resolve(), Path(args.output).resolve()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    if git(core, "rev-parse", "HEAD") != config["core_commit"] or hashlib.sha256(binary.read_bytes()).hexdigest() != config["binary_sha256"]:
        raise RuntimeError("CORE_OR_BINARY_BINDING_MISMATCH")
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text(encoding="utf-8"))
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    output.mkdir(parents=True, exist_ok=False)
    qualification = {"schema": "alva.cl-pilot-01.qualification.v1", "model_generation_calls": 0, "languages": {}}
    validation = {"schema": "alva.cl-pilot-01.cross-layer.v1", "model_generation_calls": 0, "languages": {}}
    source_files = {}
    with tempfile.TemporaryDirectory(prefix="cl-pilot-prepare-") as tmp:
        root = Path(tmp)
        trusted_dir = root / "trusted"
        trusted(core, trusted_dir, config["application_commit"])
        for language in ("ALVA", "Python"):
            project = root / language / "source"
            project.parent.mkdir()
            (export_alva(core, project, config["application_commit"], "W02-1") if language == "ALVA" else export_python(project, "W02-1"))
            host = make_host(language, project, trusted_dir, "W02-1", binary, root / language)
            task_results = {}
            for task in ("W02-1", "W02-2", "W02-3"):
                host.task = task
                task_row = host.test_suite()
                task_results[task] = suite_status(task_row)
            comment_text = comments_and_docstrings(language, project)
            forbidden = [pattern for pattern in (r"(?i)W02-[123]", r"(?i)missing depend", r"ALVA_BUILD_TARGETS",
                          r"ALVA_BUILD_DRY_RUN", r"(?i)solution location", r"(?i)suggested patch") if re.search(pattern, comment_text)]
            qualification["languages"][language] = {
                "B1_B11": task_results["W02-1"]["B1_B11"], "C1_C11": task_results["W02-1"]["C1_C11"],
                "tasks": {task: {"baseline": task_results[task]["task"], "expected": "FAIL"} for task in task_results},
                "task_failures_are_behavioral_not_infrastructure": all(task_results[t]["task"] == "FAIL" for t in task_results),
                "task_revealing_comment_hits": forbidden,
            }
            validation["languages"][language] = cross_layer(host, language)
            source_files[language] = {path: data for path, data in host.snapshot()[1].items() if path != "TASK.md"}

    slice_audit = {"schema": "alva.cl-pilot-01.slice-audit.v1", "analysis_only_never_model_visible": True,
                   "model_generation_calls": 0, "input_token_counter_calls": 0, "tasks": {}}
    for task in ("W02-1", "W02-2", "W02-3"):
        slice_audit["tasks"][task] = {}
        for language in ("ALVA", "Python"):
            payload, lines, declarations = CL00.slice_payload(language, source_files[language], config["reference_slices"][task][language])
            count = CL00.count_payload(config["input_token_counter"]["endpoint"], match.group(), config["model"],
                                       f"{task}_{language}_ANALYSIS_ONLY", payload)
            slice_audit["input_token_counter_calls"] += 1
            slice_audit["tasks"][task][language] = {
                "files": sorted(config["reference_slices"][task][language]), "named_declarations": declarations,
                "loc": sum(row["loc"] for row in declarations), "declaration_utf8_bytes": sum(row["utf8_bytes"] for row in declarations),
                "normalized_payload_utf8_bytes": len(payload), "provider_counted_input_tokens": count["provider_counted_input_tokens"],
                "payload_sha256": hashlib.sha256(payload).hexdigest(),
                "line_ranges": {path: sorted(values) for path, values in lines.items()},
                "model_visible": False, "tool_ranking_used": False, "edit_suggestions_generated": False}
    qualification["status"] = "PASS" if all(
        row["B1_B11"] == row["C1_C11"] == "PASS" and row["task_failures_are_behavioral_not_infrastructure"] and not row["task_revealing_comment_hits"]
        for row in qualification["languages"].values()) else "FAIL"
    validation["status"] = "PASS" if all(row["status"] == "PASS" for row in validation["languages"].values()) else "FAIL"
    for name, value in (("QUALIFICATION.json", qualification), ("SLICE-AUDIT.json", slice_audit), ("CROSS-LAYER-VALIDATION.json", validation)):
        (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"qualification": qualification["status"], "cross_layer": validation["status"],
                      "slice_counter_calls": slice_audit["input_token_counter_calls"], "model_generation_calls": 0}, indent=2))
    if qualification["status"] != "PASS" or validation["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
