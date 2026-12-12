"""Run exactly one PY-CAL-01 raw-source development calibration."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
FIXTURE = HERE / "fixture"
BASE = RESEARCH / "studies/wf-02-common-workflow-repair"


def load_exact(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUDGET = load_exact("wfpy_budget", BASE / "budget.py")
DRAIN = load_exact("wfpy_action_drain", RESEARCH / "studies/wf-02-tool-result-delivery-repair/workflow.py")
WORKBENCH = load_exact("wfpy_workbench", HERE / "python_workbench.py")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)


def git(repo, *arguments):
    return subprocess.check_output(["git", "-C", str(repo), *arguments]).decode().strip()


class PythonSandbox:
    def __init__(self, project, trusted, output):
        self.project, self.trusted, self.output = map(lambda p: Path(p).resolve(), (project, trusted, output))
        self.output.mkdir()

    def wrap(self, arguments):
        command = ["bwrap", "--die-with-parent", "--unshare-all", "--new-session",
                   "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib",
                   "--ro-bind", "/lib64", "/lib64", "--symlink", "/usr/bin", "/bin",
                   "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
                   "--dir", "/etc", "--ro-bind", "/etc/ld.so.cache", "/etc/ld.so.cache",
                   "--bind", str(self.project), str(self.project),
                   "--ro-bind", str(self.trusted), str(self.trusted),
                   "--bind", str(self.output), str(self.output),
                   "--setenv", "HOME", "/tmp", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
                   "--setenv", "PATH", "/usr/bin:/bin", "--chdir", str(self.project)]
        return command + ["--", *map(str, arguments)]


def provider_usage(response):
    usage = response.get("usage")
    fields = ("input_tokens", "output_tokens", "total_tokens")
    if not isinstance(usage, dict) or any(type(usage.get(key)) is not int or usage[key] < 0 for key in fields):
        raise ValueError("USAGE_MISSING_OR_INVALID")
    if usage["input_tokens"] + usage["output_tokens"] != usage["total_tokens"]:
        raise ValueError("USAGE_INCONSISTENT")
    cached = usage.get("input_tokens_details", {}).get("cached_tokens", 0)
    if type(cached) is not int or not 0 <= cached <= usage["input_tokens"]:
        raise ValueError("CACHED_USAGE_INCONSISTENT")
    return {**{key: usage[key] for key in fields}, "cached_input_tokens": cached}


def request_body(config, history, tools):
    return {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
            "input": history, "tools": tools, "parallel_tool_calls": False,
            "store": False, "stream": False, "background": False,
            "truncation": "disabled", "include": ["reasoning.encrypted_content"],
            "max_output_tokens": config["limits"]["max_output_tokens"]}


def copy_fixture(project):
    shutil.copytree(FIXTURE, project, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(HERE / "TASK.md", project / "TASK.md")
    (project / "pybuildsys").chmod(0o755)


def source_stats(project):
    paths = sorted(path for path in project.rglob("*") if path.is_file() and "__pycache__" not in path.parts)
    return {"files": [path.relative_to(project).as_posix() for path in paths],
            "utf8_bytes": sum(path.stat().st_size for path in paths),
            "loc": sum(len(path.read_text(encoding="utf-8").splitlines()) for path in paths)}


def prepare_trusted(core, trusted):
    trusted.mkdir()
    shutil.copyfile(RESEARCH / "studies/wf-02-source-observation/acceptance.py", trusted / "acceptance.py")
    for name in ("build_cases.py", "config_cases.py"):
        data = subprocess.check_output(["git", "-C", str(core), "show",
                                        f"49baab047cc749b3650404fcebc24f2724e3278e:examples/build_system/tests/{name}"])
        (trusted / name).write_bytes(data)


def preflight(config, core):
    if git(core, "rev-parse", "HEAD") != config["core_reference_commit"]:
        raise RuntimeError("CORE_REFERENCE_COMMIT_MISMATCH")
    if subprocess.run(["git", "-C", str(RESEARCH), "merge-base", "--is-ancestor",
                       config["research_start_commit"], "HEAD"]).returncode != 0:
        raise RuntimeError("RESEARCH_START_NOT_ANCESTOR")
    for repo in (core, RESEARCH):
        if git(repo, "status", "--porcelain"):
            raise RuntimeError("WORKTREE_NOT_CLEAN:" + str(repo))
    remote = git(RESEARCH, "rev-parse", "origin/" + config["branch"])
    if git(RESEARCH, "rev-parse", "HEAD") != remote:
        raise RuntimeError("RESEARCH_ORIGIN_MISMATCH")
    for name, expected in config["bindings"].items():
        path = core / name[5:] if name.startswith("core:") else RESEARCH / name
        if sha(path) != expected:
            raise RuntimeError("BINDING_MISMATCH:" + name)


def run(config, core, evidence, key):
    evidence.mkdir(mode=0o700)
    project, trusted = evidence / "source", evidence / "trusted"
    copy_fixture(project)
    prepare_trusted(core, trusted)
    sandbox = PythonSandbox(project, trusted, evidence / "test-output")
    host = WORKBENCH.Workbench(project, trusted, launcher=sandbox.wrap)
    initial_revision = host.snapshot()[0]
    initial_stats = source_stats(project)
    tools = WORKBENCH.tools()
    history = [
        {"role": "system", "content": (HERE / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")},
        {"role": "user", "content": f"Implement W02-1 from TASK.md. Start from source revision {initial_revision}."},
    ]
    metrics = {"generation_requests": 0, "input_token_counter_external_calls": 0,
               "tool_calls": 0, "read": 0, "search": 0, "edit_attempts": 0,
               "accepted_edits": 0, "rejected_edits": 0, "check": 0, "test": 0,
               "invalid_calls": 0, "host_adapter_errors": 0,
               "actual_input_tokens": 0, "actual_cached_input_tokens": 0,
               "actual_output_tokens": 0, "actual_total_tokens": 0}
    first_edit = None
    invalid = []
    source_payload_bytes = 0
    counter_cfg = config["input_token_counter"]
    counter = BUDGET.InputTokenCounter(counter_cfg["endpoint"], counter_cfg["estimate_bytes_per_token"],
                                       counter_cfg["timeout_seconds"])
    seen, started, status = set(), time.monotonic(), "REQUEST_CAP"
    save(evidence / "identity.json", {**config["slot"], "initial_revision": initial_revision,
                                      "started_at": datetime.now(timezone.utc).isoformat(), "tools": tools})

    for ordinal in range(1, config["limits"]["max_generation_requests"] + 1):
        if time.monotonic() - started >= config["limits"]["wall_seconds"]:
            status = "WALL_CAP"
            break
        if metrics["tool_calls"] >= config["limits"]["max_tool_calls"]:
            status = "TOOL_CAP"
            break
        body = request_body(config, history, tools)
        wire = BUDGET.canonical_bytes(body)
        if len(wire) > config["limits"]["max_request_bytes"]:
            decision = BUDGET.request_admission(len(wire), 0, metrics["actual_total_tokens"],
                                                config["limits"]["max_output_tokens"],
                                                config["limits"]["max_request_bytes"],
                                                config["limits"]["total_token_budget"])
            save(evidence / f"admission-{ordinal:02d}.json", decision)
            status = "REQUEST_BYTES_CAP"
            break
        count = counter.count(body, key)
        metrics["input_token_counter_external_calls"] = counter.external_calls
        save(evidence / f"input-count-{ordinal:02d}.json", count)
        decision = BUDGET.request_admission(len(wire), count["input_tokens"], metrics["actual_total_tokens"],
                                            config["limits"]["max_output_tokens"],
                                            config["limits"]["max_request_bytes"],
                                            config["limits"]["total_token_budget"])
        save(evidence / f"admission-{ordinal:02d}.json", decision)
        if not decision["admitted"]:
            status = decision["reasons"][0]
            break
        save(evidence / f"request-{ordinal:02d}.json", body)
        metrics["generation_requests"] += 1
        request = urllib.request.Request(config["responses_endpoint"], data=wire,
                                         headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        request_started = time.monotonic()
        try:
            remaining = config["limits"]["wall_seconds"] - (time.monotonic() - started)
            with urllib.request.urlopen(request, timeout=min(config["limits"]["request_timeout_seconds"], remaining)) as response_stream:
                raw = response_stream.read()
            (evidence / f"response-{ordinal:02d}.json").write_bytes(raw)
            response = json.loads(raw)
            usage = provider_usage(response)
            for source, target in (("input_tokens", "actual_input_tokens"),
                                   ("cached_input_tokens", "actual_cached_input_tokens"),
                                   ("output_tokens", "actual_output_tokens"),
                                   ("total_tokens", "actual_total_tokens")):
                metrics[target] += usage[source]
            save(evidence / f"response-accounting-{ordinal:02d}.json",
                 {"actual_usage": usage, "generation_request_seconds": time.monotonic() - request_started,
                  "request_utf8_bytes": len(wire), "input_count_record": f"input-count-{ordinal:02d}.json",
                  "admission_record": f"admission-{ordinal:02d}.json"})
        except Exception as error:
            detail = {"error_type": type(error).__name__, "message": str(error),
                      "generation_request_seconds": time.monotonic() - request_started}
            if isinstance(error, urllib.error.HTTPError):
                detail["http_status"] = error.code
                (evidence / f"http-error-{ordinal:02d}.bin").write_bytes(error.read())
            save(evidence / f"error-{ordinal:02d}.json", detail)
            status = "PROVIDER_OR_USAGE_HOLD"
            break
        if not str(response.get("model", "")).startswith(config["model"]):
            status = "MODEL_IDENTITY_HOLD"
            break
        if response.get("status") == "completed":
            history.extend(copy.deepcopy(response.get("output", [])))

        tool_index = 0
        def gate():
            if metrics["tool_calls"] >= config["limits"]["max_tool_calls"]:
                return "TOOL_CAP"
            if time.monotonic() - started >= config["limits"]["wall_seconds"]:
                return "WALL_CAP"
            return None

        def dispatch(name, arguments):
            nonlocal first_edit, source_payload_bytes
            metrics["tool_calls"] += 1
            if name == "finish":
                return {"ok": True}, "MODEL_FINISHED"
            if name in metrics:
                metrics[name] += 1
            if name == "edit":
                metrics["edit_attempts"] += 1
                if first_edit is None:
                    first_edit = {"request_ordinal": ordinal,
                                  "actual_total_tokens_before_dispatch": metrics["actual_total_tokens"],
                                  "source_payload_bytes_before_dispatch": source_payload_bytes}
            try:
                answer = host.handle({"tool": name, **arguments})
            except Exception as error:
                metrics["host_adapter_errors"] += 1
                return {"ok": False, "adapter_error": {"type": type(error).__name__, "message": str(error)}}, "HOST_ADAPTER_EXCEPTION_HOLD"
            if name == "edit":
                metrics["accepted_edits" if answer.get("ok") else "rejected_edits"] += 1
            if not answer.get("ok"):
                metrics["invalid_calls"] += 1
                invalid.append({"request_ordinal": ordinal, "tool": name, "result": answer.get("result")})
            payload = answer.get("result")
            if name == "read" and answer.get("ok") and isinstance(payload, dict) and isinstance(payload.get("text"), str):
                source_payload_bytes += len(payload["text"].encode("utf-8"))
            if name == "search" and answer.get("ok") and isinstance(payload, list):
                source_payload_bytes += sum(len(hit.get("text", "").encode("utf-8")) for hit in payload if isinstance(hit, dict))
            error = answer.get("result", {}).get("error") if isinstance(answer.get("result"), dict) else None
            terminal = "CONFLICT_ACTION_TAIL_STOP" if error in {"STALE_SOURCE_REVISION", "SOURCE_CHANGED_DURING_OPERATION"} else None
            return answer, terminal

        drained = DRAIN.drain_completed_response(response, dispatch, seen, gate)
        for record in drained["records"]:
            rendered = json.dumps(record["response"], ensure_ascii=False)
            save(evidence / f"tool-{ordinal:02d}-{tool_index:02d}.json",
                 {**record, "delivered_utf8_bytes": len(rendered.encode("utf-8"))})
            history.append({"type": "function_call_output", "call_id": record["call"]["call_id"], "output": rendered})
            tool_index += 1
        if drained["stop"]:
            status = drained["stop"]
            break
        if not drained["records"]:
            status = "MODEL_STOP"
            break

    final_revision = host.snapshot()[0]
    check_result = host.handle({"tool": "check", "revision": final_revision})
    test_result = host.handle({"tool": "test", "revision": final_revision})
    save(evidence / "final-check.json", check_result)
    save(evidence / "final-verification.json", test_result)
    input_kinds = [json.loads(path.read_text())["kind"] for path in sorted(evidence.glob("input-count-*.json"))]
    first_edit_request_tokens = None
    if first_edit:
        total = 0
        for path in sorted(evidence.glob("response-accounting-*.json")):
            current = int(path.stem.rsplit("-", 1)[1])
            if current >= first_edit["request_ordinal"]:
                break
            total += json.loads(path.read_text())["actual_usage"]["total_tokens"]
        first_edit_request_tokens = total
    tests = test_result.get("result", {}) if test_result.get("ok") else {}
    summary = {**config["slot"], "disposition": status,
               "initial_revision": initial_revision, "final_revision": final_revision,
               "metrics": metrics, "first_edit": first_edit,
               "actual_total_tokens_before_first_edit_request": first_edit_request_tokens,
               "invalid_call_details": invalid, "initial_source": initial_stats,
               "final_source": source_stats(project),
               "input_count_measured_successes": input_kinds.count("MEASURED_API_COUNT"),
               "input_count_fallbacks": input_kinds.count("ESTIMATED_NOT_MEASURED"),
               "final_check": "PASS" if check_result.get("result", {}).get("returncode") == 0 else "FAIL",
               "W02_1": tests.get("W02-1", {}).get("status"),
               "B1_B11": tests.get("B1_B11", {}).get("status"),
               "C1_C11": tests.get("C1_C11", {}).get("status"),
               "wall_seconds": time.monotonic() - started,
               "model_calls_executed": metrics["generation_requests"]}
    save(evidence / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    core = Path(args.core).resolve()
    preflight(config, core)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    result = run(config, core, Path(args.evidence).resolve(), match.group())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
