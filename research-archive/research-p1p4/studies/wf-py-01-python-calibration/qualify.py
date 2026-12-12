"""Zero-generation qualification and real cross-layer validation."""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tokenize


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
FIXTURE = HERE / "fixture"


def load_exact(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(arguments):
    process = subprocess.run(arguments, text=True, capture_output=True, timeout=180)
    return {"returncode": process.returncode, "stdout": process.stdout, "stderr": process.stderr}


def source_stats():
    files = sorted([path for path in FIXTURE.rglob("*") if path.is_file()
                    and "__pycache__" not in path.parts])
    rows, total_bytes, total_loc, total_tokens = [], 0, 0, 0
    for path in files:
        data = path.read_bytes()
        text = data.decode("utf-8")
        loc = len(text.splitlines())
        tokens = sum(1 for token in tokenize.tokenize(io.BytesIO(data).readline)
                     if token.type not in {tokenize.ENCODING, tokenize.ENDMARKER})
        rows.append({"path": path.relative_to(FIXTURE).as_posix(), "utf8_bytes": len(data),
                     "loc": loc, "python_tokenize_tokens": tokens})
        total_bytes += len(data)
        total_loc += loc
        total_tokens += tokens
    return {"files": rows, "file_count": len(rows), "utf8_source_bytes": total_bytes,
            "loc": total_loc, "source_token_count": total_tokens,
            "source_token_method": "PYTHON_STDLIB_TOKENIZE_EXCLUDING_ENCODING_AND_ENDMARKER"}


def completed(call_id, name, arguments):
    return {"status": "completed", "output": [{"type": "function_call", "call_id": call_id,
            "name": name, "arguments": json.dumps(arguments), "status": "completed"}]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    core = Path(args.core).resolve()
    workbench_module = load_exact("wfpy_qualification_workbench", HERE / "python_workbench.py")
    workflow = load_exact("wfpy_qualification_drain", RESEARCH / "studies/wf-02-tool-result-delivery-repair/workflow.py")
    runner = load_exact("wfpy_qualification_runner", HERE / "run_calibration.py")
    checks, details = {}, {}
    with tempfile.TemporaryDirectory(prefix="wfpy-qualification-") as tmp:
        root = Path(tmp)
        project, trusted = root / "source", root / "trusted"
        shutil.copytree(FIXTURE, project)
        shutil.copyfile(HERE / "TASK.md", project / "TASK.md")
        trusted.mkdir()
        shutil.copyfile(RESEARCH / "studies/wf-02-source-observation/acceptance.py", trusted / "acceptance.py")
        for name in ("build_cases.py", "config_cases.py"):
            data = subprocess.check_output(["git", "-C", str(core), "show",
                                            f"49baab047cc749b3650404fcebc24f2724e3278e:examples/build_system/tests/{name}"])
            (trusted / name).write_bytes(data)
        (project / "pybuildsys").chmod(0o755)
        executable = str(project / "pybuildsys")
        qualifications = {}
        for pass_number in (1, 2):
            qualifications[f"B1_B11_run_{pass_number}"] = run([sys.executable, str(trusted / "build_cases.py"), "--exe", executable])
            qualifications[f"C1_C11_run_{pass_number}"] = run([sys.executable, str(trusted / "config_cases.py"), "--exe", executable])
        qualifications["W02_1_baseline"] = run([sys.executable, str(trusted / "acceptance.py"), "--exe", executable, "--task", "W02-1"])
        checks["B1_B11_pass_twice"] = all(qualifications[f"B1_B11_run_{n}"]["returncode"] == 0 for n in (1, 2))
        checks["C1_C11_pass_twice"] = all(qualifications[f"C1_C11_run_{n}"]["returncode"] == 0 for n in (1, 2))
        baseline = qualifications["W02_1_baseline"]
        checks["W02_1_baseline_expected_fail"] = baseline["returncode"] == 1 and "missing dependency must reject" in baseline["stdout"]
        sandbox = runner.PythonSandbox(project, trusted, root / "test-output")
        host = workbench_module.Workbench(project, trusted, launcher=sandbox.wrap)
        seen, records, history = set(), [], []

        def deliver(call_id, name, arguments, gate=lambda: None):
            response = completed(call_id, name, arguments)
            def dispatch(tool, values):
                if tool == "finish":
                    return {"ok": True}, "MODEL_FINISHED"
                return host.handle({"tool": tool, **values}), None
            drained = workflow.drain_completed_response(response, dispatch, seen, gate)
            records.append({"name": name, "drained": drained})
            for record in drained["records"]:
                history.append({"type": "function_call_output", "call_id": record["call"]["call_id"],
                                "output": json.dumps(record["response"])})
            return drained

        revision_call = deliver("q-revision", "revision", {})
        revision = revision_call["records"][0]["response"]["source_revision"]
        search = deliver("q-search", "search", {"revision": revision, "text": "topological_order"})
        read = deliver("q-read", "read", {"revision": revision, "path": "pybuild/model.py", "start_line": 1, "line_count": 20})
        invalid = deliver("q-invalid", "read", {"revision": revision, "path": "pybuild/model.py", "line_count": 101})
        old = '"""Idiomatic Python behavior twin for the WF-01 build-system fixture."""'
        new = old + "  "
        edit = deliver("q-edit", "edit", {"revision": revision, "path": "pybuild/__init__.py", "old": old, "new": new})
        edited_revision = edit["records"][0]["response"]["source_revision"]
        stale = deliver("q-stale", "edit", {"revision": revision, "path": "pybuild/__init__.py", "old": new, "new": old})
        reverse = deliver("q-reverse", "edit", {"revision": edited_revision, "path": "pybuild/__init__.py", "old": new, "new": old})
        restored_revision = reverse["records"][0]["response"]["source_revision"]
        check = deliver("q-check", "check", {"revision": restored_revision})
        tests = deliver("q-tests", "test", {"revision": restored_revision})
        duplicate = workflow.drain_completed_response(completed("q-tests", "test", {"revision": restored_revision}),
                                                       lambda *_: ({"ok": True}, None), seen)
        gated = workflow.drain_completed_response(completed("q-gated", "read", {"revision": restored_revision,
                                                       "path": "TASK.md"}), lambda *_: ({"ok": True}, None), set(),
                                                   gate=lambda: "TOOL_CAP")
        checks.update({
            "revision_delivered": revision_call["records"][0]["response"]["ok"] is True,
            "search_list_delivered": isinstance(search["records"][0]["response"]["result"], list),
            "read_dict_delivered": isinstance(read["records"][0]["response"]["result"], dict),
            "structured_read_error": invalid["records"][0]["response"]["result"]["error"] == "INVALID_READ_RANGE",
            "reversible_edit_restores_revision": restored_revision == revision,
            "stale_revision_rejected": stale["records"][0]["response"]["result"]["error"] == "STALE_SOURCE_REVISION",
            "check_pass": check["records"][0]["response"]["result"].get("returncode") == 0,
            "test_contract_expected": (
                tests["records"][0]["response"]["result"]["W02-1"]["status"] == "FAIL"
                and tests["records"][0]["response"]["result"]["B1_B11"]["status"] == "PASS"
                and tests["records"][0]["response"]["result"]["C1_C11"]["status"] == "PASS"
            ),
            "duplicate_call_id_not_reexecuted": duplicate["stop"] == "DUPLICATE_OR_MISSING_CALL_ID_HOLD" and not duplicate["records"],
            "gate_blocks_dispatch": gated["stop"] == "TOOL_CAP" and not gated["records"],
            "function_call_outputs_constructed": len(history) == len(
                [record for item in records for record in item["drained"]["records"]]),
        })
        details["qualification_processes"] = qualifications
        details["cross_layer_records"] = records
    stats = source_stats()
    result = {
        "schema": "wf-py-01-qualification-v1", "status": "PASS" if all(checks.values()) else "FAIL",
        "generation_calls": 0, "checks": checks, "source": stats,
        "runtime": {"python": sys.version, "implementation": sys.implementation.name},
        "behavior_differences": [
            "The baseline intentionally ignores manifest dependencies absent from the current manifest set; this is the W02-1 gap.",
            "Directory fsync is attempted and explicitly tolerated when the host platform does not support it."
        ],
        "details": details,
    }
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "generation_calls", "checks", "source", "runtime", "behavior_differences")}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
