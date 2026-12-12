#!/usr/bin/env python3
"""Repair 01 runtime: provider-minimum guard with otherwise frozen behavior."""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path


PROVIDER_MIN_MAX_OUTPUT_TOKENS = 16
PROVIDER_MIN_REASON = "PROVIDER_MINIMUM_UNREACHABLE_WITHIN_FROZEN_BUDGET"


def budget_decision(remaining_output: int, remaining_total: int) -> dict:
    cap = min(32768, remaining_output, remaining_total)
    binding = []
    if remaining_output == cap:
        binding.append("OUTPUT_TOKEN")
    if remaining_total == cap:
        binding.append("TOTAL_TOKEN")
    if cap <= 0:
        action, reason = "BUDGET_EXHAUSTED", "FROZEN_BUDGET_EXHAUSTED"
    elif cap < PROVIDER_MIN_MAX_OUTPUT_TOKENS:
        action, reason = "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON
    else:
        action, reason = "REQUEST", None
    return {"action": action, "max_output_tokens": cap, "reason_code": reason,
            "remaining_output_budget": remaining_output,
            "remaining_total_token_budget": remaining_total,
            "provider_minimum": PROVIDER_MIN_MAX_OUTPUT_TOKENS,
            "binding_budgets": binding}


def request_body(base, package: dict, history: list[dict], cap: int) -> dict:
    return {"model": base.MODEL, "instructions": base.COMMON_INSTRUCTIONS, "input": history,
            "tools": package["tools"], "reasoning": {"effort": "high"},
            "max_output_tokens": cap, "parallel_tool_calls": False, "store": False,
            "background": False, "stream": False, "truncation": "disabled",
            "prompt_cache_key": package["session_id"]}


def old_request_body(base, package: dict, history: list[dict], remaining_output: int, remaining_total: int) -> dict:
    """Exact pre-repair constructor, retained only for mechanical equivalence tests."""
    return {"model": base.MODEL, "instructions": base.COMMON_INSTRUCTIONS, "input": history,
            "tools": package["tools"], "reasoning": {"effort": "high"},
            "max_output_tokens": min(32768, remaining_output, remaining_total),
            "parallel_tool_calls": False, "store": False, "background": False,
            "stream": False, "truncation": "disabled", "prompt_cache_key": package["session_id"]}


def next_ordinal(provider, session_id: str) -> int:
    roots = [provider.evidence]
    historical = getattr(provider, "historical_evidence", None)
    if historical is not None:
        roots.append(historical)
    ordinals = []
    for root in roots:
        for path in (root / "raw-responses" / session_id).glob("*.manifest.json"):
            try:
                ordinals.append(int(path.name.split(".")[0]))
            except ValueError:
                pass
    return max(ordinals, default=0) + 1


def run_conversation(base, provider, package: dict, runtime, history: list[dict] | None = None,
                     recovery_prompt: str | None = None, recovery_single_response: bool = False,
                     resume: dict | None = None, checkpoint=None, ordinal_base: int | None = None) -> dict:
    resume = resume or {}
    history = list(resume.get("history") or history or base.make_history(package))
    if recovery_prompt:
        history.append({"role": "user", "content": [{"type": "input_text", "text": recovery_prompt}]})
    totals = Counter(resume.get("usage") or {})
    manifests, responses = list(resume.get("request_manifests") or []), list(resume.get("responses") or [])
    start = time.monotonic()
    prior_wall = float(resume.get("wall_seconds") or 0)
    terminal = "MODEL_DECLARED_COMPLETE"
    termination_detail = None
    max_requests = 1 if recovery_single_response else 1000000
    for _ in range(max_requests):
        if runtime.finished:
            terminal = "COMPLETED"
            break
        if prior_wall + time.monotonic() - start >= 1200:
            terminal = "SESSION_WALLCLOCK_EXHAUSTED"
            break
        decision = budget_decision(base.MAX_OUTPUT - totals["output_tokens"], base.MAX_TOTAL - totals["total_tokens"])
        if decision["action"] != "REQUEST":
            terminal = "SESSION_BUDGET_EXHAUSTED"
            termination_detail = decision
            break
        body = request_body(base, package, history, decision["max_output_tokens"])
        if ordinal_base is None:
            ordinal = next_ordinal(provider, package["session_id"])
        else:
            ordinal = ordinal_base + len(manifests) + 1
        existing_manifest = provider.evidence / "raw-responses" / package["session_id"] / f"{ordinal:03d}.manifest.json"
        if existing_manifest.is_file():
            manifest = base.read_json(existing_manifest)
            if manifest.get("request_body_sha256") != base.sha_bytes(base.canonical(body)) or manifest.get("http_status") != 200:
                raise RuntimeError("HOLD_V2_REPAIR_CHECKPOINT_REQUEST_MISMATCH")
            response = base.read_json(Path(manifest["raw_response_path"]))
        else:
            response, manifest = provider.request(package["session_id"], ordinal, body)
        manifests.append(manifest)
        responses.append({"id": response.get("id"), "model": response.get("model"),
                          "status": response.get("status"), "assistant_output": base.response_text(response)})
        totals.update(manifest["usage"])
        history.extend(response.get("output", []))
        calls = [item for item in response.get("output", []) if item.get("type") == "function_call"]
        if not calls:
            terminal = "MODEL_DECLARED_COMPLETE"
            break
        for call in calls:
            try:
                arguments = json.loads(call.get("arguments") or "{}")
            except json.JSONDecodeError:
                arguments = {}
            result = runtime.execute(call.get("name", ""), arguments)
            history.append({"type": "function_call_output", "call_id": call.get("call_id"),
                            "output": json.dumps(result, ensure_ascii=False, sort_keys=True)})
        if runtime.finished:
            terminal = "COMPLETED"
        elif recovery_single_response:
            terminal = "COMPLETED"
        if checkpoint is not None:
            checkpoint({"history": history, "usage": dict(totals), "request_manifests": manifests,
                        "responses": responses, "tool_transcript": runtime.tool_events,
                        "runtime_finished": runtime.finished,
                        "wall_seconds": prior_wall + time.monotonic() - start})
        if runtime.finished or recovery_single_response:
            break
    result = {"terminal_disposition": terminal, "history": history, "usage": dict(totals),
              "request_manifests": manifests, "responses": responses,
              "tool_transcript": runtime.tool_events, "wall_seconds": prior_wall + time.monotonic() - start}
    if termination_detail is not None:
        result["termination_detail"] = termination_detail
    return result


def install(base) -> None:
    base.run_conversation = lambda provider, package, runtime, history=None, recovery_prompt=None, recovery_single_response=False: run_conversation(
        base, provider, package, runtime, history, recovery_prompt, recovery_single_response)


class RepairProviderMixin:
    historical_evidence = None
