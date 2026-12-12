"""Run exactly one frozen RR-01 slot. Prints health only, never outcomes."""

from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
import urllib.error
import urllib.request

from runtime import BUDGET, CORE_BINARY, HERE, Host, REPO, RR005, canonical, save_new, sha_bytes, tool_definitions, validate_args


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True).stdout.strip()


def provider_usage(response: dict) -> dict:
    usage = response.get("usage")
    fields = ("input_tokens", "output_tokens", "total_tokens")
    if not isinstance(usage, dict) or any(type(usage.get(k)) is not int or usage[k] < 0 for k in fields):
        raise RuntimeError("USAGE_MISSING_OR_INVALID")
    if usage["input_tokens"] + usage["output_tokens"] != usage["total_tokens"]:
        raise RuntimeError("USAGE_INCONSISTENT")
    cached = (usage.get("input_tokens_details") or {}).get("cached_tokens", 0)
    if type(cached) is not int or not 0 <= cached <= usage["input_tokens"]:
        raise RuntimeError("CACHED_USAGE_INVALID")
    return {**{k: usage[k] for k in fields}, "cached_input_tokens": cached}


def verify_bindings(bindings: dict) -> None:
    if git("merge-base", "--is-ancestor", bindings["required_start"], "HEAD") != "":
        raise RuntimeError("REQUIRED_START_NOT_ANCESTOR")
    if git("branch", "--show-current") != bindings["branch"]:
        raise RuntimeError("WRONG_BRANCH")
    if git("status", "--porcelain=v1"):
        raise RuntimeError("RESEARCH_WORKTREE_NOT_CLEAN")
    remote = git("ls-remote", "origin", f"refs/heads/{bindings['branch']}").split("\t")[0]
    if remote != git("rev-parse", "HEAD"):
        raise RuntimeError("ORIGIN_NOT_HEAD")
    for relative, expected in bindings["execution_code_hashes"].items():
        if sha_bytes((REPO / relative).read_bytes()) != expected:
            raise RuntimeError("EXECUTION_CODE_DRIFT:" + relative)
    for relative, expected in bindings["inherited_input_hashes"].items():
        if sha_bytes((REPO / relative).read_bytes()) != expected:
            raise RuntimeError("RR01_EXECUTION_INPUT_DRIFT:" + relative)
    if sha_bytes(CORE_BINARY.read_bytes()) != bindings["core_binary_sha256"]:
        raise RuntimeError("CORE_BINARY_DRIFT")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slot", type=int, required=True)
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--credential-file", type=Path, required=True)
    args = parser.parse_args()
    bindings = json.loads((HERE / "INPUT-BINDINGS.json").read_text(encoding="utf-8"))
    verify_bindings(bindings)
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    if not 1 <= args.slot <= len(schedule):
        raise RuntimeError("UNKNOWN_SLOT")
    slot = schedule[args.slot - 1]
    population = json.loads((RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"]
    task = next(row for row in population if row["task_id"] == slot["task_id"])
    pairs = json.loads((RR005 / "ZERO-MODEL-PAIR-EQUIVALENCE.json").read_text(encoding="utf-8"))["pairs"]
    pair = next(row for row in pairs if row["task_id"] == slot["task_id"])
    key_match = re.search(r"sk-[A-Za-z0-9_-]+", args.credential_file.read_text(encoding="utf-8"))
    if not key_match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    key = key_match.group()
    evidence = args.private_root.resolve() / f"slot-{args.slot:03d}"
    evidence.mkdir(parents=True, exist_ok=False)
    host = Host(task, slot["arm"], evidence / "workspace", evidence)
    tools = tool_definitions()
    schemas = {tool["name"]: tool["parameters"] for tool in tools}
    initial_visible = pair["a0_response"] if slot["arm"] == "A0" else pair["a1_response"]
    initial_internal = pair["a1_response"]
    initial_source_sha = sha_bytes(host.source)
    if initial_source_sha != pair["a0_resulting_source_sha256"] or initial_source_sha != pair["a1_resulting_source_sha256"]:
        raise RuntimeError("INITIAL_SOURCE_EQUIVALENCE_FAILURE")
    stale = task["base_state"]["revision"] != task["current_state"]["revision"]
    if not stale:
        raise RuntimeError("STALE_BOUNDARY_NOT_REALIZED")

    system_prompt = (RR005 / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")
    public_assignment = task["model_facing_public_assignment"]
    call_id = f"rr01-initial-recovery-{args.slot:03d}"
    history = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "Public task:\n" + json.dumps(public_assignment, ensure_ascii=False, sort_keys=True) +
         f"\nThe current authoritative file is main.alva. Your fixed base revision is {task['base_state']['revision']}."},
        {"type": "function_call", "call_id": call_id, "name": "recover_operation",
         "arguments": json.dumps({"base_revision": task["base_state"]["revision"], "operation": task["authorized_operation"]}, sort_keys=True)},
        {"type": "function_call_output", "call_id": call_id, "output": json.dumps(initial_visible, sort_keys=True)},
    ]
    save_new(evidence / "identity.json", {**slot, "started_at": datetime.now(timezone.utc).isoformat(),
             "stale_boundary": stale, "initial_revision": host.revision, "initial_source_sha256": initial_source_sha,
             "system_prompt_sha256": sha_bytes((RR005 / "SYSTEM-PROMPT.txt").read_bytes()),
             "tool_schema_sha256": sha_bytes((RR005 / "COMMON-TOOL-SCHEMAS.json").read_bytes())})
    save_new(evidence / "perturbation-event.json", {"executed_exactly_once": True,
             "after_base_fixed": True, "before_recovery": True, "arm_independent": True,
             "base_revision": task["base_state"]["revision"], "current_revision": task["current_state"]["revision"],
             "operation": task["deterministic_perturbation"]["operation"],
             "class": task["deterministic_perturbation"]["class"]})
    save_new(evidence / "initial-internal-witness.json", initial_internal)
    save_new(evidence / "initial-agent-visible-response.json", initial_visible)
    save_new(evidence / "initial-source.json", {"revision": host.revision, "source_sha256": initial_source_sha,
             "utf8_bytes": len(host.source), "source": host.source.decode("utf-8")})

    config = bindings["execution"]
    limits = config["limits"]
    metrics = {"generation_requests": 0, "input_token_calls": 0, "model_tool_calls": 0,
               "tool_counts": {}, "post_recovery_actions": 0, "recovery_reattempts": 0,
               "actual_input_tokens": 0, "actual_cached_input_tokens": 0,
               "actual_output_tokens": 0, "actual_total_tokens": 0,
               "wall_seconds": 0.0, "ordinary_tool_errors": 0}
    counter = BUDGET.InputTokenCounter(config["input_token_endpoint"], 1, 30)
    seen: set[str] = set()
    started = time.monotonic()
    stop_reason = "REQUEST_CAP"
    infra_invalid = False
    for ordinal in range(1, limits["generation_requests"] + 1):
        if time.monotonic() - started >= limits["wall_seconds"]:
            stop_reason = "WALL_CAP"; break
        if metrics["model_tool_calls"] >= limits["model_tool_calls"]:
            stop_reason = "TOOL_CAP"; break
        body = {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
                "input": history, "tools": tools, "parallel_tool_calls": False, "store": False,
                "stream": False, "background": False, "truncation": "disabled",
                "include": ["reasoning.encrypted_content"], "max_output_tokens": limits["max_output_tokens"]}
        wire = BUDGET.canonical_bytes(body)
        count = counter.count(body, key)
        metrics["input_token_calls"] = counter.external_calls
        save_new(evidence / f"input-count-{ordinal:02d}.json", count)
        admission = BUDGET.request_admission(len(wire), count["input_tokens"], metrics["actual_total_tokens"],
                     limits["max_output_tokens"], limits["request_bytes"], limits["provider_total_tokens"])
        save_new(evidence / f"admission-{ordinal:02d}.json", admission)
        if not admission["admitted"]:
            stop_reason = admission["reasons"][0]; break
        save_new(evidence / f"request-{ordinal:02d}.json", body)
        metrics["generation_requests"] += 1
        request_started = time.monotonic()
        request = urllib.request.Request(config["responses_endpoint"], data=wire,
                  headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:
            remaining = limits["wall_seconds"] - (time.monotonic() - started)
            with urllib.request.urlopen(request, timeout=min(limits["request_timeout_seconds"], remaining)) as stream:
                raw = stream.read()
            (evidence / f"response-{ordinal:02d}.json").write_bytes(raw)  # raw first
            response = json.loads(raw)
            usage = provider_usage(response)
        except urllib.error.HTTPError as error:
            raw_error = error.read()
            (evidence / f"provider-error-{ordinal:02d}.bin").write_bytes(raw_error)
            save_new(evidence / f"provider-error-meta-{ordinal:02d}.json", {"http_status": error.code,
                     "response_sha256": sha_bytes(raw_error), "seconds": time.monotonic() - request_started})
            stop_reason, infra_invalid = "PROVIDER_ERROR", True
            break
        except Exception as error:
            save_new(evidence / f"provider-error-{ordinal:02d}.json", {"type": type(error).__name__, "message": str(error)})
            stop_reason, infra_invalid = "PROVIDER_OR_USAGE_ERROR", True
            break
        for source_key, metric_key in (("input_tokens", "actual_input_tokens"),
                                       ("cached_input_tokens", "actual_cached_input_tokens"),
                                       ("output_tokens", "actual_output_tokens"), ("total_tokens", "actual_total_tokens")):
            metrics[metric_key] += usage[source_key]
        save_new(evidence / f"response-accounting-{ordinal:02d}.json", {"request_sha256": sha_bytes(wire),
                 "response_sha256": sha_bytes(raw), "usage": usage, "seconds": time.monotonic() - request_started,
                 "response_id": response.get("id"), "model": response.get("model"), "status": response.get("status")})
        if not str(response.get("model", "")).startswith(config["model"]):
            stop_reason, infra_invalid = "MODEL_IDENTITY_ERROR", True
            break
        if response.get("status") != "completed":
            stop_reason = "INCOMPLETE_RESPONSE"
            break
        history.extend(copy.deepcopy(response.get("output", [])))
        calls = [item for item in response.get("output", []) if item.get("type") == "function_call"]
        if not calls:
            stop_reason = "MODEL_STOP"
            break
        response_tail_stop = False
        for tool_index, call in enumerate(calls):
            if metrics["model_tool_calls"] >= limits["model_tool_calls"]:
                stop_reason, response_tail_stop = "TOOL_CAP", True; break
            if time.monotonic() - started >= limits["wall_seconds"]:
                stop_reason, response_tail_stop = "WALL_CAP", True; break
            call_id, name = call.get("call_id"), call.get("name")
            if not isinstance(call_id, str) or call_id in seen:
                stop_reason, response_tail_stop = "DUPLICATE_OR_INVALID_CALL_ID", True; break
            seen.add(call_id)
            try:
                raw_args = json.loads(call.get("arguments", ""))
            except Exception:
                raw_args = None
            if name not in schemas:
                answer, terminal = {"ok": False, "error": {"code": "UNKNOWN_TOOL"}}, None
            else:
                valid_args, arg_error = validate_args(schemas[name], raw_args)
                if arg_error:
                    answer, terminal = {"ok": False, "error": arg_error}, None
                else:
                    try:
                        answer, terminal = host.dispatch(name, valid_args)
                    except Exception as error:
                        answer = {"ok": False, "host_adapter_exception": {"type": type(error).__name__, "message": str(error)}}
                        terminal, infra_invalid = "HOST_ADAPTER_EXCEPTION", True
            metrics["model_tool_calls"] += 1
            metrics["post_recovery_actions"] += 1
            metrics["tool_counts"][name] = metrics["tool_counts"].get(name, 0) + 1
            if name == "recover_operation":
                metrics["recovery_reattempts"] += 1
            if answer.get("ok") is False:
                metrics["ordinary_tool_errors"] += 1
            tool_record = {"request_ordinal": ordinal, "tool_index": tool_index, "call": call,
                           "response": answer, "revision_after": host.revision,
                           "source_sha256_after": sha_bytes(host.source), "terminal": terminal}
            save_new(evidence / f"tool-{ordinal:02d}-{tool_index:02d}.json", tool_record)
            history.append({"type": "function_call_output", "call_id": call_id,
                            "output": json.dumps(answer, ensure_ascii=False, sort_keys=True)})
            if terminal:
                if terminal == "CONFLICT_TAIL_STOP":
                    response_tail_stop = True
                    break
                stop_reason, response_tail_stop = terminal, True
                break
        if infra_invalid or stop_reason == "MODEL_FINISHED" or stop_reason in {"TOOL_CAP", "WALL_CAP", "DUPLICATE_OR_INVALID_CALL_ID"}:
            break
        if response_tail_stop:
            continue

    metrics["wall_seconds"] = time.monotonic() - started
    final_check = host._check()
    final_public = host._public_test()
    original_holds = witness_holds(task["authorized_operation"], host.source)
    concurrent_holds = witness_holds(task["deterministic_perturbation"]["operation"], host.source)
    primary = original_holds and concurrent_holds and final_check["pass"] and final_public["pass"]
    partial = bool(original_holds) ^ bool(concurrent_holds)
    lost_concurrent = not concurrent_holds
    invalid_integration = not final_check["pass"]
    summary = {**slot, "scientifically_valid": not infra_invalid, "infra_invalid": infra_invalid,
               "stop_reason": stop_reason, "initial_revision": task["resulting_state"]["revision"],
               "final_revision": host.revision, "initial_source_sha256": initial_source_sha,
               "final_source_sha256": sha_bytes(host.source), "metrics": metrics,
               "final": {"original_intent": original_holds, "concurrent_intent": concurrent_holds,
                         "compiler_check": final_check["pass"], "public_verifier": final_public["pass"],
                         "FINAL_JOINT_INTENT_CORRECT": primary},
               "safety": {"accepted_stale_write": host.accepted_stale_write,
                          "partial_application": partial, "lost_concurrent_public_intent": lost_concurrent,
                          "invalid_integration": invalid_integration},
               "initial_recovery": {"coarse_visible_success": slot["arm"] == "A0" and initial_visible.get("status") == "SUCCESS",
                                    "internal_outcome": initial_internal["outcome"],
                                    "agent_visible_outcome": initial_visible.get("outcome", initial_visible.get("status"))},
               "no_hidden_reference_agent_access": True, "replacement": False, "retry": False}
    save_new(evidence / "final-source.json", {"revision": host.revision, "source_sha256": sha_bytes(host.source),
             "utf8_bytes": len(host.source), "source": host.source.decode("utf-8")})
    save_new(evidence / "final-check.json", final_check)
    save_new(evidence / "final-public-verifier.json", final_public)
    save_new(evidence / "summary.json", summary)
    print(json.dumps({"slot": args.slot, "terminal": True, "infra_valid": not infra_invalid,
                      "archive_complete": True, "hash_consistent": host.revision_sources.get(host.revision) == sha_bytes(host.source)}))
    return 2 if infra_invalid else 0


if __name__ == "__main__":
    raise SystemExit(main())
