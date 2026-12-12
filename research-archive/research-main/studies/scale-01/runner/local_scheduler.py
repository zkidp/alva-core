"""Sequential no-retry slot controller. Transport is injected; CLI makes no requests."""
import hashlib
import json
import queue
import itertools
import random
import threading
import time
from dataclasses import dataclass

from local_tool_service import InfrastructureFault, canonical
from study_ledger import BudgetExhausted, LedgerHold


def make_schedule(tasks, sizes, repetitions, seed):
    """Deterministic paired blocks, balanced arm order, concurrency one."""
    if repetitions < 1 or len(set(tasks)) != len(tasks) or len(set(sizes)) != len(sizes):
        raise ValueError("Unique tasks/sizes and positive repetitions required")
    rng = random.Random(seed)
    blocks = [(task, size, repeat) for task in sorted(tasks) for size in sorted(sizes)
              for repeat in range(1, repetitions + 1)]
    rng.shuffle(blocks)
    orders = list(itertools.permutations(("T0", "T1", "N")))
    rng.shuffle(orders)
    return [{"task": task, "size": size, "repeat": repeat, "arm": arm}
            for index, (task, size, repeat) in enumerate(blocks) for arm in orders[index % len(orders)]]


class QuotaFault(InfrastructureFault):
    pass


class UnconfirmedTimeout(InfrastructureFault):
    pass


class ConfirmedTimeout(Exception):
    """Transport terminated generation, or a disposable local worker was reaped."""


@dataclass(frozen=True)
class Limits:
    observations: int
    reported_tokens: int
    active_seconds: float

    def __post_init__(self):
        if min(self.observations, self.reported_tokens, self.active_seconds) <= 0:
            raise ValueError("Positive limits required")


def provider_usage(raw):
    raw = raw if isinstance(raw, dict) else {}
    details = raw.get("completion_tokens_details")
    details = details if isinstance(details, dict) else {}
    prompts = raw.get("prompt_tokens_details")
    prompts = prompts if isinstance(prompts, dict) else {}
    return {"input": raw.get("prompt_tokens"),
            "cached_input": raw.get("prompt_cache_hit_tokens", prompts.get("cached_tokens")),
            "output": raw.get("completion_tokens"), "reasoning": details.get("reasoning_tokens"),
            "total": raw.get("total_tokens")}


def bounded_transport(transport, payload, timeout):
    results = queue.Queue()
    def run():
        try:
            results.put((True, transport(payload, timeout)))
        except BaseException as error:
            results.put((False, error))
    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    try:
        ok, result = results.get(timeout=timeout)
    except queue.Empty:
        raise UnconfirmedTimeout("REQUEST_TERMINATION_UNCONFIRMED_NO_RETRY") from None
    if not ok:
        raise result
    return result


class Scheduler:
    def __init__(self, *, clock=time.monotonic):
        self.clock, self.stopped, self.records = clock, False, []

    def run(self, entries, service_factory, transport, prompts, public_tasks, limits, api_parameters, *,
            sink=None, ledger=None, reservation=None, stage=None, registration=None):
        """One service per entry. Caller supplies frozen schedule and private sink.

        Service factories must clean up partial construction on failure. Setup,
        tool work, provider work and teardown all receive separate timing.
        api_parameters is explicit and cannot override messages or schemas.
        """
        if set(api_parameters) & {"messages", "tools"}:
            raise ValueError("API parameters cannot override messages/tools")
        if getattr(transport, "requires_ledger", False) is True and (ledger is None or reservation is None):
            raise LedgerHold("PROVIDER_TRANSPORT_REQUIRES_RESERVATION_LEDGER")
        for entry in entries:
            if self.stopped:
                break
            record = {"entry": entry, "status": "FAIL", "http_requests": 0,
                      "requests": [], "usage": [], "observations": 0, "fault": None}
            transport_receipt_start = len(getattr(transport, "receipts", []))
            service = None
            setup_start = self.clock()
            active_start = None
            try:
                service = service_factory(entry)
                record["setup_seconds"] = self.clock() - setup_start
                arm = entry["arm"]
                messages = [{"role": "system", "content": prompts[arm]},
                            {"role": "user", "content": public_tasks[entry["task"]]}]
                record["schema_sha256"] = hashlib.sha256(canonical(service.tools)).hexdigest()
                record["schema_tokens"] = len(service.tokenize(canonical(service.tools).decode()))
                record["system_tokens"] = len(service.tokenize(prompts[arm]))
                record["system_sha256"] = hashlib.sha256(prompts[arm].encode()).hexdigest()
                active_start = self.clock()
                excluded_evaluation = 0.0
                total = 0
                call_ids = set()
                while True:
                    elapsed = self.clock() - active_start - excluded_evaluation
                    if elapsed >= limits.active_seconds or total >= limits.reported_tokens or record["observations"] >= limits.observations:
                        record["stop_reason"] = "OBSERVATION_LIMIT"
                        break
                    payload = dict(api_parameters, messages=messages, tools=service.tools)
                    request_record = {"sha256": hashlib.sha256(canonical(payload)).hexdigest(),
                                      "message_count": len(messages)}
                    attempt = ledger.reserve(stage, registration, request_record["sha256"], reservation) if ledger else None
                    if attempt is not None:
                        request_record["ledger_attempt"] = attempt
                    record["requests"].append(request_record)
                    record["http_requests"] += 1
                    request_start = self.clock()
                    try:
                        response = bounded_transport(transport, payload, limits.active_seconds - elapsed)
                    except Exception as error:
                        reported = getattr(error, "usage", None)
                        response_hash = getattr(error, "response_sha256", None)
                        record["usage"].append(reported or provider_usage(None))
                        request_record.update(usage=reported, response_sha256=response_hash)
                        if ledger:
                            ledger.settle(attempt, response_hash, reported)
                        raise
                    request_record["seconds"] = self.clock() - request_start
                    usage = provider_usage(response.get("usage") if isinstance(response, dict) else None)
                    record["usage"].append(usage)
                    request_record["usage"] = usage
                    request_record["response_sha256"] = hashlib.sha256(canonical(response)).hexdigest()
                    if ledger:
                        ledger.settle(attempt, request_record["response_sha256"], usage)
                    if not isinstance(response, dict) or response.get("error"):
                        raise InfrastructureFault("PROVIDER_ERROR_RESPONSE")
                    if api_parameters.get("model") and response.get("model") != api_parameters["model"]:
                        raise InfrastructureFault("PROVIDER_MODEL_MISMATCH")
                    if type(usage["total"]) is not int or usage["total"] < 0:
                        raise InfrastructureFault("MISSING_PROVIDER_TOTAL")
                    total += usage["total"]
                    choice = response["choices"][0]
                    message = choice["message"]
                    messages.append(message)
                    reason = choice.get("finish_reason")
                    if reason == "insufficient_system_resource":
                        raise InfrastructureFault("PROVIDER_INSUFFICIENT_RESOURCE")
                    if reason not in ("stop", "tool_calls", "length", "content_filter"):
                        raise InfrastructureFault("UNKNOWN_FINISH_REASON")
                    if total >= limits.reported_tokens or self.clock() - active_start - excluded_evaluation >= limits.active_seconds:
                        record["stop_reason"] = "OBSERVATION_LIMIT"
                        break
                    calls = message.get("tool_calls") or []
                    if reason != "tool_calls" or not calls:
                        record["stop_reason"] = reason
                        break
                    for index, call in enumerate(calls):
                        if record["observations"] >= limits.observations or self.clock() - active_start - excluded_evaluation >= limits.active_seconds:
                            record["stop_reason"] = "OBSERVATION_LIMIT"
                            break
                        call_id = call["id"]
                        if not isinstance(call_id, str) or not call_id or call_id in call_ids:
                            raise InfrastructureFault("INVALID_OR_DUPLICATE_CALL_ID")
                        call_ids.add(call_id)
                        record["observations"] += 1
                        try:
                            args = json.loads(call["function"]["arguments"])
                        except (ValueError, TypeError):
                            args = None
                        result = service.call(call["function"]["name"], args)
                        excluded_evaluation += service.records[-1].get("evaluation_seconds", 0)
                        messages.append({"role": "tool", "tool_call_id": call["id"], "content": result["content"]})
                        if result["status"] == "TIMEOUT":
                            raise ConfirmedTimeout()
                        if result["status"] == "PUBLISHED":
                            record["status"] = "PASS"
                            record["stop_reason"] = "PUBLISHED_AND_REOPENED"
                            break
                        if result.get("terminal"):
                            record["stop_reason"] = "SERVICE_TERMINAL"
                            break
                        if result.get("conflict"):
                            for withheld in calls[index + 1:]:
                                withheld_id = withheld["id"]
                                if not isinstance(withheld_id, str) or not withheld_id or withheld_id in call_ids:
                                    raise InfrastructureFault("INVALID_OR_DUPLICATE_CALL_ID")
                                call_ids.add(withheld_id)
                                messages.append({"role": "tool", "tool_call_id": withheld_id,
                                                 "content": '{"status":"WITHHELD","reason":"STALE_ACTION_TAIL"}'})
                            break
                    if record.get("stop_reason") in ("PUBLISHED_AND_REOPENED", "OBSERVATION_LIMIT", "SERVICE_TERMINAL"):
                        break
                record["reported_token_total"] = total
                record["evaluation_seconds_excluded_from_active"] = excluded_evaluation
            except BudgetExhausted:
                record["status"] = "FAIL" if record["http_requests"] else "NOT_RUN"
                record["stop_reason"] = "STUDY_BUDGET_INSUFFICIENT"
                self.stopped = True
            except ConfirmedTimeout:
                record["stop_reason"] = "CONFIRMED_TIMEOUT"
            except Exception as error:
                record["status"], record["fault"] = "UNKNOWN", type(error).__name__
                record["stop_reason"] = "FIRST_INFRASTRUCTURE_FAULT_STOP"
                self.stopped = True
            finally:
                record["http_receipts"] = [{key: item.get(key) for key in ("request_number", "http_status")}
                    for item in getattr(transport, "receipts", [])[transport_receipt_start:]]
                known = [item["total"] for item in record["usage"] if type(item["total"]) is int and item["total"] >= 0]
                record["known_reported_token_total"] = sum(known)
                record["reported_token_total"] = sum(known) if len(known) == record["http_requests"] else None
                if active_start is not None:
                    record["evaluation_seconds_excluded_from_active"] = locals().get("excluded_evaluation", 0)
                record["setup_seconds"] = record.get("setup_seconds", self.clock() - setup_start)
                if active_start is not None:
                    record["active_seconds"] = self.clock() - active_start - record.get("evaluation_seconds_excluded_from_active", 0)
                teardown = self.clock()
                if service is not None:
                    try:
                        record["service"] = service.receipt()
                    except Exception as error:
                        record["status"], record["fault"], self.stopped = "UNKNOWN", type(error).__name__, True
                    finally:
                        try:
                            service.close()
                        except Exception as error:
                            record["status"], record["fault"], self.stopped = "UNKNOWN", type(error).__name__, True
                record["teardown_seconds"] = self.clock() - teardown
                self.records.append(record)
                if sink is not None:
                    try:
                        sink(record)
                    except Exception:
                        self.stopped = True
                        raise
        return self.records
