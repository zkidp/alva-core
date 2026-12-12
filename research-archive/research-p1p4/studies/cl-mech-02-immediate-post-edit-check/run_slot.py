"""Execute one frozen CL-PILOT-01 slot; never schedules another slot."""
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
import time
import urllib.error
import urllib.request


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SOURCE = HERE.parent / "cl-pilot-01-raw-source"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PREP = load("clpilot02_prepare_runtime", SOURCE / "prepare.py")
WB = PREP.WB
DRAIN = load("clpilot02_host_repair", HERE.parent / "cl-pilot-01-host-repair-01" / "host_repair.py")
POST_EDIT = load("clmech02_post_edit_check", HERE / "post_edit_check.py")
BUDGET = load("clpilot_budget", HERE.parent / "wf-02-common-workflow-repair" / "budget.py")
ADAPTER = load("clpilot_adapter", HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py")


def save(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def git_content_clean(repo):
    unstaged = subprocess.run(["git", "-C", str(repo), "diff", "--quiet"]).returncode == 0
    staged = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"]).returncode == 0
    untracked = git(repo, "ls-files", "--others", "--exclude-standard")
    return unstaged and staged and not untracked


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


def request_body(config, history):
    return {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
            "input": history, "tools": WB.tools(), "parallel_tool_calls": False,
            "store": False, "stream": False, "background": False,
            "truncation": "disabled", "include": ["reasoning.encrypted_content"],
            "max_output_tokens": config["limits"]["max_output_tokens"]}


def read_accounting(records, source_paths, relevant, cutoff=None):
    seen = set()
    revisited = set()
    values = {"successful_reads": 0, "unique_source_bytes": 0, "unique_relevant_source_bytes": 0,
              "duplicate_source_bytes": 0,
              "unique_source_lines": 0, "revisited_source_line_instances": 0,
              "distinct_source_lines_revisited": 0, "relevant_delivered_bytes": 0,
              "other_source_delivered_bytes": 0, "non_source_read_bytes": 0}
    for row in records:
        if cutoff is not None and row["ordinal"] >= cutoff:
            continue
        record = row["record"]
        if record["call"].get("name") != "read" or record["response"].get("ok") is not True:
            continue
        result = record["response"].get("result")
        if not isinstance(result, dict) or not isinstance(result.get("text"), str):
            continue
        values["successful_reads"] += 1
        args = json.loads(record["call"]["arguments"])
        path = args["path"].replace("\\", "/")
        if path not in source_paths:
            values["non_source_read_bytes"] += len(result["text"].encode("utf-8"))
            continue
        start = result["actual_range"]["start_line"]
        for offset, text in enumerate(result["text"].splitlines(keepends=True)):
            coordinate = (path, start + offset)
            size = len(text.encode("utf-8"))
            if coordinate in seen:
                values["duplicate_source_bytes"] += size
                values["revisited_source_line_instances"] += 1
                revisited.add(coordinate)
            else:
                seen.add(coordinate)
                values["unique_source_bytes"] += size
            if start + offset in relevant.get(path, set()):
                values["relevant_delivered_bytes"] += size
                if coordinate in seen and coordinate not in revisited:
                    values["unique_relevant_source_bytes"] += size
            else:
                values["other_source_delivered_bytes"] += size
    values["unique_source_lines"] = len(seen)
    values["distinct_source_lines_revisited"] = len(revisited)
    return values


def status_of(row):
    return row.get("status", "INFRASTRUCTURE_HOLD" if "infrastructure_error" in row else
                   ("PASS" if row.get("returncode") == 0 else "FAIL"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--slot", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    core, binary, evidence = Path(args.core).resolve(), Path(args.binary).resolve(), Path(args.evidence).resolve()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    slots = {slot["id"]: slot for slot in config["execution_order"]}
    if args.slot not in slots:
        raise RuntimeError("UNKNOWN_FROZEN_SLOT")
    slot = slots[args.slot]
    if git(core, "rev-parse", "HEAD") != config["core_commit"] or hashlib.sha256(binary.read_bytes()).hexdigest() != config["binary_sha256"]:
        raise RuntimeError("CORE_OR_BINARY_BINDING_MISMATCH")
    if not git_content_clean(RESEARCH) or git(RESEARCH, "rev-parse", "HEAD") != git(RESEARCH, "rev-parse", "origin/" + config["branch"]):
        raise RuntimeError("RESEARCH_NOT_CLEAN_OR_PUSHED")
    if subprocess.run(["git", "-C", str(RESEARCH), "merge-base", "--is-ancestor", config["research_start_commit"], "HEAD"]).returncode:
        raise RuntimeError("RESEARCH_START_NOT_ANCESTOR")
    qualification = json.loads((SOURCE / "QUALIFICATION.json").read_text(encoding="utf-8"))
    cross_layer = json.loads((SOURCE / "CROSS-LAYER-VALIDATION.json").read_text(encoding="utf-8"))
    slices = json.loads((SOURCE / "SLICE-AUDIT.json").read_text(encoding="utf-8"))
    freeze = json.loads((HERE / "EXECUTION-FREEZE.json").read_text(encoding="utf-8"))
    for name, expected in freeze["bindings"].items():
        if hashlib.sha256((RESEARCH / name).read_bytes()).hexdigest() != expected["sha256"]:
            raise RuntimeError("PREPARATION_BINDING_MISMATCH:" + name)
    if qualification["status"] != "PASS" or cross_layer["status"] != "PASS":
        raise RuntimeError("ZERO_MODEL_GATE_NOT_PASS")
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text(encoding="utf-8"))
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    evidence.mkdir(mode=0o700)
    project, trusted_dir = evidence / "source", evidence / "trusted"
    if slot["language"] == "ALVA":
        project.mkdir()
        PREP.export_alva(core, project, config["application_commit"], slot["task"])
    else:
        PREP.export_python(project, slot["task"])
    PREP.trusted(core, trusted_dir, config["application_commit"])
    host = PREP.make_host(slot["language"], project, trusted_dir, slot["task"], binary, evidence)
    initial_revision, initial_files = host.snapshot()
    source_paths = set(path for path in initial_files if path != "TASK.md")
    relevant = {path: set(lines) for path, lines in slices["tasks"][slot["task"]][slot["language"]]["line_ranges"].items()}
    history = [
        {"role": "system", "content": (SOURCE / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")},
        {"role": "user", "content": f"Implement {slot['task']} from TASK.md. Start from source revision {initial_revision}. Work only through the supplied tools."},
    ]
    metrics = {"generation_requests": 0, "input_token_counter_external_calls": 0, "tool_calls": 0,
               "reads": 0, "searches": 0, "edit_attempts": 0, "accepted_edits": 0, "rejected_edits": 0,
               "checks": 0, "tests": 0, "invalid_tools": 0, "host_adapter_defects": 0,
               "actual_input_tokens": 0, "actual_cached_input_tokens": 0,
               "actual_output_tokens": 0, "actual_total_tokens": 0,
               "automatic_post_edit_checks": 0, "automatic_post_edit_check_wall_seconds": 0.0,
               "automatic_post_edit_check_child_user_cpu_seconds": 0.0,
               "automatic_post_edit_check_child_system_cpu_seconds": 0.0,
               "automatic_post_edit_check_response_bytes": 0,
               "automatic_post_edit_check_diagnostic_bytes": 0}
    counter = BUDGET.InputTokenCounter(config["input_token_counter"]["endpoint"],
        config["input_token_counter"]["estimate_bytes_per_token"], config["input_token_counter"]["timeout_seconds"])
    seen, records, automatic_checks = set(), [], []
    first_edit = None
    started = time.monotonic()
    stop = "REQUEST_CAP"
    save(evidence / "identity.json", {**slot, "classification": config["classification"],
        "initial_revision": initial_revision, "started_at": datetime.now(timezone.utc).isoformat(),
        "tools": WB.tools(), "analysis_slice_model_visible": False})
    for ordinal in range(1, config["limits"]["max_generation_requests"] + 1):
        if time.monotonic() - started >= config["limits"]["wall_seconds"]:
            stop = "WALL_CAP"; break
        if metrics["tool_calls"] >= config["limits"]["max_tool_calls"]:
            stop = "TOOL_CAP"; break
        body = request_body(config, history)
        wire = BUDGET.canonical_bytes(body)
        if len(wire) > config["limits"]["max_request_bytes"]:
            stop = "REQUEST_BYTES_CAP"; break
        count = counter.count(body, match.group())
        metrics["input_token_counter_external_calls"] = counter.external_calls
        save(evidence / f"input-count-{ordinal:02d}.json", count)
        decision = BUDGET.request_admission(len(wire), count["input_tokens"], metrics["actual_total_tokens"],
            config["limits"]["max_output_tokens"], config["limits"]["max_request_bytes"], config["limits"]["total_token_budget"])
        save(evidence / f"admission-{ordinal:02d}.json", decision)
        if not decision["admitted"]:
            stop = decision["reasons"][0]; break
        before_request_tokens = metrics["actual_total_tokens"]
        save(evidence / f"request-{ordinal:02d}.json", body)
        metrics["generation_requests"] += 1
        request = urllib.request.Request(config["responses_endpoint"], data=wire,
            headers={"Authorization": "Bearer " + match.group(), "Content-Type": "application/json"})
        request_started = time.monotonic()
        try:
            remaining = config["limits"]["wall_seconds"] - (time.monotonic() - started)
            with urllib.request.urlopen(request, timeout=min(config["limits"]["request_timeout_seconds"], remaining)) as response_stream:
                raw = response_stream.read()
            (evidence / f"response-{ordinal:02d}.json").write_bytes(raw)
            response = json.loads(raw)
            usage = provider_usage(response)
            for source, target in (("input_tokens", "actual_input_tokens"), ("cached_input_tokens", "actual_cached_input_tokens"),
                                   ("output_tokens", "actual_output_tokens"), ("total_tokens", "actual_total_tokens")):
                metrics[target] += usage[source]
            save(evidence / f"response-accounting-{ordinal:02d}.json", {"actual_usage": usage,
                "generation_request_seconds": time.monotonic() - request_started, "request_utf8_bytes": len(wire)})
        except Exception as error:
            detail = {"error_type": type(error).__name__, "message": str(error),
                      "generation_request_seconds": time.monotonic() - request_started}
            if isinstance(error, urllib.error.HTTPError):
                detail["http_status"] = error.code
                (evidence / f"http-error-{ordinal:02d}.bin").write_bytes(error.read())
            save(evidence / f"error-{ordinal:02d}.json", detail)
            stop = "PROVIDER_OR_USAGE_HOLD"; break
        if not str(response.get("model", "")).startswith(config["model"]):
            stop = "MODEL_IDENTITY_HOLD"; break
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
            nonlocal tool_index, first_edit
            metrics["tool_calls"] += 1
            if name == "read": metrics["reads"] += 1
            elif name == "search": metrics["searches"] += 1
            elif name == "check": metrics["checks"] += 1
            elif name == "test": metrics["tests"] += 1
            elif name == "edit": metrics["edit_attempts"] += 1
            answer, terminal, automatic = POST_EDIT.execute(name, arguments, host,
                {"edits": metrics["accepted_edits"]}, slot["condition"], ADAPTER,
                config["limits"]["max_post_edit_check_delivery_utf8_bytes"])
            if automatic is not None:
                metrics["automatic_post_edit_checks"] += 1
                metrics["automatic_post_edit_check_wall_seconds"] += automatic["wall_seconds"]
                metrics["automatic_post_edit_check_child_user_cpu_seconds"] += automatic["child_user_cpu_seconds"]
                metrics["automatic_post_edit_check_child_system_cpu_seconds"] += automatic["child_system_cpu_seconds"]
                metrics["automatic_post_edit_check_response_bytes"] += automatic["delivery_envelope_utf8_bytes"]
                metrics["automatic_post_edit_check_diagnostic_bytes"] += automatic["diagnostic_utf8_bytes"]
                automatic_checks.append({"request_ordinal": ordinal, "tool_index": tool_index, **automatic})
            if name == "edit":
                if isinstance(answer, dict) and answer.get("ok") is True:
                    metrics["accepted_edits"] += 1
                    if first_edit is None:
                        first_edit = {"request_ordinal": ordinal, "actual_tokens_before_request": before_request_tokens,
                                      "actual_tokens_before_dispatch": metrics["actual_total_tokens"]}
                else:
                    metrics["rejected_edits"] += 1
            if isinstance(answer, dict) and answer.get("ok") is False:
                metrics["invalid_tools"] += 1
            if isinstance(answer, dict) and "adapter_error" in answer:
                metrics["host_adapter_defects"] += 1
            return answer, terminal
        schemas = {tool["name"]: tool["parameters"] for tool in WB.tools()}
        drained = DRAIN.drain_completed_response(response, dispatch, seen, schemas, gate)
        for record in drained["records"]:
            rendered = json.dumps(record["response"], ensure_ascii=False)
            saved = {**record, "delivered_utf8_bytes": len(rendered.encode("utf-8"))}
            save(evidence / f"tool-{ordinal:02d}-{tool_index:02d}.json", saved)
            records.append({"ordinal": ordinal, "record": saved})
            history.append({"type": "function_call_output", "call_id": record["call"]["call_id"], "output": rendered})
            tool_index += 1
        if drained["stop"]:
            stop = drained["stop"]; break
        if not drained["records"]:
            stop = "MODEL_STOP"; break
    final_revision = host.snapshot()[0]
    final_check = host.handle({"tool": "check", "revision": final_revision})
    final_test = host.handle({"tool": "test", "revision": final_revision})
    save(evidence / "final-check.json", final_check)
    save(evidence / "final-verification.json", final_test)
    all_reads = read_accounting(records, source_paths, relevant)
    pre_reads = read_accounting(records, source_paths, relevant, first_edit["request_ordinal"] if first_edit else None)
    slice_bytes = slices["tasks"][slot["task"]][slot["language"]]["declaration_utf8_bytes"]
    if first_edit:
        first_edit["pre_edit_unique_source_bytes"] = pre_reads["unique_source_bytes"]
        first_edit["pre_edit_relevant_slice_coverage"] = pre_reads["unique_relevant_source_bytes"] / slice_bytes if slice_bytes else None
    tests = final_test.get("result", {}) if final_test.get("ok") else {}
    build = tests.get("build", {})
    compile_failed = "infrastructure_error" not in build and build.get("returncode") not in (None, 0)
    if compile_failed:
        task_status = b_status = c_status = "COMPILE_FAIL"
    else:
        task_status = status_of(tests.get("task", {}))
        b_status, c_status = status_of(tests.get("B1_B11", {})), status_of(tests.get("C1_C11", {}))
    summary = {**slot, "classification": config["classification"], "entered_action_loop": metrics["tool_calls"] > 0,
        "stop_reason": stop, "initial_revision": initial_revision, "final_revision": final_revision,
        "source_changed": initial_revision != final_revision, "metrics": metrics, "first_accepted_edit": first_edit,
        "automatic_post_edit_checks": automatic_checks,
        "trajectory_source_accounting": all_reads, "final_check": status_of(final_check.get("result", {})),
        "final_task_correctness": task_status, "B1_B11": b_status, "C1_C11": c_status,
        "host_or_adapter_defect": metrics["host_adapter_defects"] > 0 or
            stop in {"PROVIDER_OR_USAGE_HOLD", "MODEL_IDENTITY_HOLD", "HOST_ADAPTER_EXCEPTION_HOLD"} or
            any(value == "INFRASTRUCTURE_HOLD" for value in (task_status, b_status, c_status)),
        "wall_seconds": time.monotonic() - started, "model_generation_calls": metrics["generation_requests"],
        "automatic_retries": 0, "replacement_runs": 0}
    save(evidence / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
