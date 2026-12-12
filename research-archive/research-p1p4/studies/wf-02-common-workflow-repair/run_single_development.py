"""One prospective W02-1/T development integration run. Never schedules a wave."""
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
FROZEN = HERE.parent / "wf-02-source-observation"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(FROZEN))
import budget
import evaluation
from sandbox import Sandbox
import workflow


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def export_source(core, destination, commit):
    names = git(core, "ls-tree", "-r", "--name-only", commit, "examples/build_system").splitlines()
    for name in names:
        target = destination / Path(name).relative_to("examples/build_system")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(subprocess.check_output(["git", "-C", str(core), "show", f"{commit}:{name}"]))


def provider_usage(response):
    usage = response.get("usage")
    fields = ("input_tokens", "output_tokens", "total_tokens")
    if not isinstance(usage, dict) or any(type(usage.get(k)) is not int or usage[k] < 0 for k in fields):
        raise ValueError("USAGE_MISSING_OR_INVALID")
    if usage["input_tokens"] + usage["output_tokens"] != usage["total_tokens"]:
        raise ValueError("USAGE_INCONSISTENT")
    cached = usage.get("input_tokens_details", {}).get("cached_tokens", 0)
    if type(cached) is not int or not 0 <= cached <= usage["input_tokens"]:
        raise ValueError("CACHED_USAGE_INCONSISTENT")
    return {**{key: usage[key] for key in fields}, "cached_input_tokens": cached}


def initial_history(config, initial_revision):
    prompt = (HERE / config["prompt_path"]).read_text(encoding="utf-8")
    return [
        {"role": "system", "content": prompt},
        {"role": "user", "content": (
            f"Implement {config['slot']['task']} from TASKS.md. Start from source revision "
            f"{initial_revision}. Read the public requirements and tests. Work only through your supplied tools."
        )},
    ]


def request_body(config, history, tools):
    return {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
            "input": history, "tools": tools, "parallel_tool_calls": False,
            "store": False, "stream": False, "background": False,
            "truncation": "disabled", "include": ["reasoning.encrypted_content"],
            "max_output_tokens": config["limits"]["max_output_tokens"]}


def run(config, core, binary, evidence, key):
    slot = config["slot"]
    evidence.mkdir(mode=0o700)
    project = evidence / "source"
    project.mkdir()
    export_source(core, project, config["application_commit"])
    shutil.copyfile(FROZEN / "TASKS.md", project / "TASKS.md")
    trusted = evidence / "trusted"
    trusted.mkdir()
    for name in ("acceptance.py", "build_cases.py", "config_cases.py"):
        source = FROZEN / name if name == "acceptance.py" else project / "tests" / name
        shutil.copyfile(source, trusted / name)

    spec = importlib.util.spec_from_file_location("source_workbench", core / "scripts/source_workbench.py")
    workbench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(workbench)
    started = time.monotonic()
    isolation = Sandbox(project, binary, [evidence / "build", evidence / "final-build"], trusted, evidence / "cargo")
    host = workbench.Workbench(project, binary, slot["arm"], evidence / "build", trusted / "acceptance.py", slot["task"])
    original_command = host.command
    host.command = lambda args, cwd=None: original_command(isolation.wrap(args), cwd)
    initial = host.snapshot()[0]
    tools = workflow.tools_for(workbench, slot["arm"])
    history = initial_history(config, initial)
    state = {"impact": None, "impact_after_edits": None, "edits": 0}
    metrics = {"generation_requests": 0, "input_token_counter_external_calls": 0,
               "tool_calls": 0, "observations": 0, "edits": 0,
               "actual_input_tokens": 0, "actual_cached_input_tokens": 0,
               "actual_output_tokens": 0, "actual_total_tokens": 0,
               "host_wall_seconds": 0.0, "host_cpu_seconds": 0.0, "child_cpu_seconds": 0.0}
    counter_cfg = config["input_token_counter"]
    counter = budget.InputTokenCounter(counter_cfg.get("endpoint"), counter_cfg["estimate_bytes_per_token"],
                                       counter_cfg["timeout_seconds"])
    seen = set()
    status = "REQUEST_CAP"
    save(evidence / "identity.json", {**slot, "initial_revision": initial,
                                      "started_at": datetime.now(timezone.utc).isoformat(),
                                      "compiler_sha256": sha(binary), "tools": tools,
                                      "common_contract": config["common_contract"]})

    for ordinal in range(1, config["limits"]["max_generation_requests"] + 1):
        if time.monotonic() - started >= config["limits"]["wall_seconds"]:
            status = "WALL_CAP"
            break
        if metrics["tool_calls"] >= config["limits"]["max_tool_calls"]:
            status = "TOOL_CAP"
            break
        body = request_body(config, history, tools)
        wire = budget.canonical_bytes(body)
        if len(wire) > config["limits"]["max_request_bytes"]:
            decision = budget.request_admission(len(wire), 0, metrics["actual_total_tokens"],
                                                config["limits"]["max_output_tokens"],
                                                config["limits"]["max_request_bytes"],
                                                config["limits"]["total_token_budget"])
            save(evidence / f"admission-{ordinal:02d}.json", decision)
            status = "REQUEST_BYTES_CAP"
            break
        count = counter.count(body, key)
        metrics["input_token_counter_external_calls"] = counter.external_calls
        save(evidence / f"input-count-{ordinal:02d}.json", count)
        decision = budget.request_admission(len(wire), count["input_tokens"], metrics["actual_total_tokens"],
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
                                         headers={"Authorization": "Bearer " + key,
                                                  "Content-Type": "application/json"})
        request_started = time.monotonic()
        try:
            remaining = config["limits"]["wall_seconds"] - (time.monotonic() - started)
            with urllib.request.urlopen(request, timeout=min(config["limits"]["request_timeout_seconds"], remaining)) as received:
                raw = received.read()
            (evidence / f"response-{ordinal:02d}.json").write_bytes(raw)
            response = json.loads(raw)
            usage = provider_usage(response)
            metrics["actual_input_tokens"] += usage["input_tokens"]
            metrics["actual_cached_input_tokens"] += usage["cached_input_tokens"]
            metrics["actual_output_tokens"] += usage["output_tokens"]
            metrics["actual_total_tokens"] += usage["total_tokens"]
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
            nonlocal tool_index
            metrics["tool_calls"] += 1
            answer, terminal = workflow.execute_call(name, arguments, host, state)
            accounting = answer.get("accounting", {}) if isinstance(answer, dict) else {}
            for key_name in ("host_wall_seconds", "host_cpu_seconds", "child_cpu_seconds"):
                metrics[key_name] += accounting.get(key_name.replace("host_", "") if key_name == "host_wall_seconds" else key_name, 0.0)
            metrics["edits"] = state["edits"]
            if name == "observe":
                metrics["observations"] += 1
            return answer, terminal

        drained = workflow.drain_completed_response(response, dispatch, seen, gate)
        for record in drained["records"]:
            rendered = json.dumps(record["response"], ensure_ascii=False)
            save(evidence / f"tool-{ordinal:02d}-{tool_index:02d}.json",
                 {**record, "delivered_utf8_bytes": len(rendered.encode())})
            history.append({"type": "function_call_output", "call_id": record["call"]["call_id"], "output": rendered})
            tool_index += 1
        if drained["stop"]:
            status = drained["stop"]
            break
        if not drained["records"]:
            status = "MODEL_STOP"
            break

    verification_started = time.monotonic()
    result = evaluation.evaluate(binary, project, evidence / "final-build", slot["task"], trusted, isolation.wrap)
    final_revision = host.snapshot()[0]
    summary = {**slot, "disposition": status, "initial_revision": initial,
               "final_revision": final_revision, "verification": result["status"],
               "metrics": metrics, "initial_impact": state["impact"],
               "impact_after_edits": state["impact_after_edits"],
               "wall_seconds": time.monotonic() - started,
               "final_verification_wall_seconds": time.monotonic() - verification_started,
               "model_calls_executed": metrics["generation_requests"]}
    save(evidence / "final-verification.json", result)
    save(evidence / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()
    config = json.loads((HERE / "SINGLE-W02-1-T-CONFIG.json").read_text())
    if git(core, "rev-parse", "HEAD") != config["core_commit"]:
        raise SystemExit("CORE_COMMIT_MISMATCH")
    if sha(binary) != config["binary_sha256"]:
        raise SystemExit("BINARY_SHA256_MISMATCH")
    for repo in (core, HERE):
        if git(repo, "status", "--porcelain"):
            raise SystemExit("WORKTREE_NOT_CLEAN")
        if git(repo, "rev-parse", "HEAD") != git(repo, "rev-parse", "@{upstream}"):
            raise SystemExit("ORIGIN_MISMATCH")
    for name, expected in config["bindings"].items():
        path = core / name[5:] if name.startswith("core:") else HERE / name
        if sha(path) != expected:
            raise SystemExit("BINDING_MISMATCH:" + name)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise SystemExit("CREDENTIAL_NOT_FOUND")
    result = run(config, core, binary, Path(args.evidence).resolve(), match.group())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
