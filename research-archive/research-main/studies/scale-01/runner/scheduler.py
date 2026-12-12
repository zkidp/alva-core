"""Serial, callback-driven engineering controller; contains no provider client.

Synthetic tests may exercise this now. Scientific launch requires a separately
authorized, exact execution freeze; this module does not grant that authority.
The original syntax pilot/controller remains unchanged.
"""
from dataclasses import dataclass
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import time

from tool_service import AdapterHold


def wire(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


class WaveHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Limits:
    requests: int
    tools: int
    tokens: int
    wall_seconds: float
    output_tokens: int
    request_bytes: int

    def __post_init__(self):
        if any(type(v) is not int or v <= 0 for v in (self.requests, self.tools, self.tokens,
                                                     self.output_tokens, self.request_bytes)):
            raise ValueError("Positive integer resource bounds required")
        if type(self.wall_seconds) not in (int, float) or not math.isfinite(self.wall_seconds) or self.wall_seconds <= 0:
            raise ValueError("Positive finite wall bound required")


class Journal:
    """Append-only private evidence. Never reopen an executed slot as a retry."""
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=False)
        self.stream = (self.root / "events.jsonl").open("x", encoding="utf-8")

    def record(self, event, **fields):
        self.stream.write(json.dumps({"event": event, **fields}, ensure_ascii=False) + "\n")
        self.stream.flush()
        os.fsync(self.stream.fileno())

    def close(self):
        self.stream.close()


def usage(response):
    raw = response.get("usage")
    if not isinstance(raw, dict):
        raise WaveHold("USAGE_UNKNOWN")
    keys = ("input_tokens", "output_tokens", "total_tokens")
    if any(type(raw.get(k)) is not int or raw[k] < 0 for k in keys):
        raise WaveHold("USAGE_UNKNOWN")
    if raw["input_tokens"] + raw["output_tokens"] != raw["total_tokens"]:
        raise WaveHold("USAGE_INCONSISTENT")
    # Cache/reasoning are subsets, not subtracted/added to total. Missing stays null.
    for key, bound in (("cached_input_tokens", "input_tokens"), ("reasoning_output_tokens", "output_tokens")):
        if raw.get(key) is not None and (type(raw[key]) is not int or not 0 <= raw[key] <= raw[bound]):
            raise WaveHold("USAGE_INCONSISTENT")
    return {k: raw.get(k) for k in (*keys, "cached_input_tokens", "reasoning_output_tokens")}


def run_slot(provider, service, request_base, journal, limits, *, clock=time.monotonic,
             cancelled=lambda: False, count_tokens=None):
    """provider(request)->normalized *complete* turn; never retries a submission.

    The provider callback must enforce its frozen request timeout and normalize
    response/usage without dropping actual reasoning continuation. This core
    does not claim a provider-hard token limit or a preemptive wall deadline.
    """
    started = clock()
    messages = copy.deepcopy(request_base["messages"])
    used = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    subsets = {"cached_input_tokens": 0, "reasoning_output_tokens": 0}
    requests = tools = 0
    tool_reply_tokens = 0 if count_tokens else None
    calls = set()
    journal.record("slot_started", limits=vars(limits), request_base_sha256=digest(wire(request_base)))
    if count_tokens:
        journal.record("local_context_counts",
                       system_tokens=sum(count_tokens(m["content"]) for m in messages if m["role"] == "system"),
                       tool_schema_tokens=count_tokens(wire(service.tools).decode()))

    def stop(reason):
        result = {"stop_reason": reason, "requests": requests, "tools": tools, "usage": {**used, **subsets},
                  "wall_seconds": clock() - started, "local_tool_reply_tokens": tool_reply_tokens}
        journal.record("slot_terminal", **result)
        return result

    while True:
        if cancelled():
            return stop("CANCELLED")
        if clock() - started >= limits.wall_seconds:
            return stop("WALL_OBSERVATION")
        if requests >= limits.requests or used["total_tokens"] >= limits.tokens:
            return stop("REQUEST_OR_TOKEN_OBSERVATION")
        if tools >= limits.tools:
            return stop("TOOL_LIMIT")
        request = copy.deepcopy(request_base)
        request.update(messages=copy.deepcopy(messages), tools=copy.deepcopy(service.tools),
                       max_tokens=limits.output_tokens, parallel_tool_calls=False)
        prepare_wire = getattr(provider, "wire_request", wire)
        request_wire = prepare_wire(request)
        journal.record("request_admission", ordinal=requests + 1, used=copy.deepcopy(used),
                       request_bytes=len(request_wire), limits=vars(limits))
        if len(request_wire) > limits.request_bytes:
            return stop("REQUEST_BYTE_LIMIT")
        requests += 1
        journal.record("provider_attempt", ordinal=requests, request=json.loads(request_wire),
                       request_sha256=digest(request_wire))
        try:
            perform = getattr(provider, "perform", None)
            if perform:
                def record_http(event, **fields):
                    journal.record(event, ordinal=requests, **fields)
                response = perform(request_wire, limits.wall_seconds - (clock() - started), record_http)
            else:
                response = provider(request)
        except WaveHold as exc:
            journal.record("provider_hold", ordinal=requests, reason=str(exc))
            raise
        except Exception as exc:
            journal.record("provider_transport_unknown", ordinal=requests, exception_type=type(exc).__name__)
            raise WaveHold("PROVIDER_TRANSPORT_UNKNOWN_NO_RETRY") from exc
        journal.record("provider_response", ordinal=requests, response=response,
                       normalized_response_sha256=digest(wire(response)))
        charged = usage(response)
        for key in used:
            used[key] += charged[key]
        for key in subsets:
            subsets[key] = None if subsets[key] is None or charged[key] is None else subsets[key] + charged[key]
        journal.record('usage_recorded', ordinal=requests, usage={**used, **subsets})
        if response.get('status') not in ('completed', 'incomplete'):
            raise WaveHold('PROVIDER_FAILED_OR_UNKNOWN_TERMINAL')
        if response.get("status") != "completed":
            return stop("INCOMPLETE_RESPONSE_NO_DISPATCH")
        message = response.get("message")
        if not isinstance(message, dict) or message.get("role") != "assistant":
            raise WaveHold("INVALID_PROVIDER_MESSAGE")
        messages.append(copy.deepcopy(message))
        actions = message.get("tool_calls", [])
        if not isinstance(actions, list):
            raise WaveHold("INVALID_PROVIDER_ACTION_LIST")
        if not actions:
            return stop("MODEL_STOP_WITHOUT_PUBLICATION")
        # Drain legal returned actions despite crossing the provider-token threshold.
        for index, action in enumerate(actions):
            if cancelled():
                return stop("CANCELLED_ACTION_WITHHELD")
            if clock() - started >= limits.wall_seconds:
                return stop("WALL_ACTION_WITHHELD")
            if tools >= limits.tools:
                return stop("TOOL_LIMIT_ACTION_WITHHELD")
            if (not isinstance(action, dict) or action.get('type') != 'function'
                    or not isinstance(action.get("id"), str) or not action["id"]):
                raise WaveHold("INVALID_TOOL_CALL_ID")
            call_id = action["id"]
            if call_id in calls:
                return stop("DUPLICATE_CALL_NO_REEXECUTION")
            calls.add(call_id)
            function = action.get("function", {})
            if not isinstance(function, dict) or not isinstance(function.get("name"), str):
                raise WaveHold("INVALID_FUNCTION_ENVELOPE")
            try:
                arguments = json.loads(function["arguments"])
            except (KeyError, TypeError, ValueError):
                tools += 1
                reply = json.dumps({"status": "REJECTED", "reason": "INVALID_ARGUMENT_JSON"})
                journal.record("tool_rejected", call_id=call_id, reply=reply)
            else:
                tools += 1
                dispatched_at = time.monotonic()
                journal.record("tool_dispatch_started", call_id=call_id, name=function["name"], arguments=arguments)
                try:
                    reply = service.call(function["name"], arguments)
                except Exception as exc:
                    journal.record("tool_outcome_unknown", call_id=call_id, exception_type=type(exc).__name__)
                    raise WaveHold("HOST_FAILURE_NO_BLIND_RETRY") from exc
                journal.record("tool_dispatch_completed", call_id=call_id, reply=reply,
                               reply_bytes=len(reply.encode()), seconds=time.monotonic() - dispatched_at)
            if count_tokens:
                local = count_tokens(reply)
                tool_reply_tokens += local
                code = (reply.split("\n", 1)[1] if function["name"] in
                        ("read", "read_target", "read_type") and reply.startswith("code ") and "\n" in reply else None)
                journal.record("local_reply_tokens", call_id=call_id, tokens=local,
                               direct_code_payload_tokens=count_tokens(code) if code is not None else None)
            messages.append({"role": "tool", "tool_call_id": call_id, "content": reply})
            if service.finished:
                return stop("SERVICE_TERMINAL")
            if getattr(service, "last_conflict", False):
                # Delivered output stays in history; no action tail based on the old state.
                journal.record("conflict_tail_stopped", call_id=call_id)
                # Chat Completions continuation needs one reply per advertised
                # call ID. A withheld reply records the decision without dispatch.
                for withheld in actions[index + 1:]:
                    withheld_id = withheld.get("id") if isinstance(withheld, dict) else None
                    if not isinstance(withheld_id, str) or not withheld_id or withheld_id in calls:
                        return stop("INVALID_OR_DUPLICATE_WITHHELD_CALL_NO_REEXECUTION")
                    calls.add(withheld_id)
                    reply = '{"status":"WITHHELD","reason":"STALE_ACTION_TAIL"}'
                    messages.append({"role": "tool", "tool_call_id": withheld_id, "content": reply})
                    local = count_tokens(reply) if count_tokens else None
                    if count_tokens:
                        tool_reply_tokens += local
                    journal.record("action_withheld", call_id=withheld_id, reply=reply,
                                   reply_bytes=len(reply.encode()), local_reply_tokens=local)
                break


def run_wave(schedule, root, make_service, provider, request_for, limits, *, count_tokens=None):
    """Exact supplied order; new service/session every slot; first common fault stops."""
    identities = [row["id"] for row in schedule]
    if any(not isinstance(name, str) or not name or name in (".", "..") or
           any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in name)
           for name in identities):
        raise ValueError("Unsafe schedule slot ID")
    if len(set(identities)) != len(identities):
        raise ValueError("Schedule slot IDs must be unique")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    rows = []
    for slot in schedule:
        journal = Journal(root / slot["id"])
        service = None
        setup = time.monotonic()
        try:
            service = make_service(slot)
            journal.record("service_ready", setup_seconds=time.monotonic() - setup)
            outcome = run_slot(provider, service, request_for(slot), journal, limits, count_tokens=count_tokens)
            rows.append({"id": slot["id"], **outcome})
        except Exception as exc:
            journal.record("wave_hold", exception_type=type(exc).__name__,
                           reason=str(exc) if isinstance(exc, WaveHold) else "UNEXPECTED_HOST_EXCEPTION")
            rows.append({"id": slot["id"], "stop_reason": "GLOBAL_INFRASTRUCTURE_HOLD"})
            break
        finally:
            cleanup = time.monotonic()
            try:
                if service:
                    service.close()
                journal.record("cleanup_done", seconds=time.monotonic() - cleanup)
            except Exception as exc:
                journal.record("cleanup_unconfirmed", exception_type=type(exc).__name__)
                rows[-1]["stop_reason"] = "GLOBAL_INFRASTRUCTURE_HOLD"
            finally:
                journal.close()
        if rows[-1]["stop_reason"] == "GLOBAL_INFRASTRUCTURE_HOLD":
            break
    (root / "SUMMARY.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    return rows
