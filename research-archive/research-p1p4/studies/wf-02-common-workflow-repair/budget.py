"""Prospective WF-02 request admission with explicit, non-overloaded units."""
import json
import math
import time
import urllib.error
import urllib.request


COUNTABLE_FIELDS = ("model", "input", "tools", "reasoning", "parallel_tool_calls")


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def estimate_input_tokens(request_bytes, divisor):
    if type(divisor) is not int or divisor < 1:
        raise ValueError("invalid estimate divisor")
    return math.ceil(request_bytes / divisor)


class InputTokenCounter:
    def __init__(self, endpoint, estimate_bytes_per_token=1, timeout=30, opener=None):
        self.endpoint = endpoint
        self.estimate_bytes_per_token = estimate_bytes_per_token
        self.timeout = timeout
        self.opener = opener or urllib.request.urlopen
        self.external_calls = 0

    def count(self, response_body, authorization):
        count_body = {key: response_body[key] for key in COUNTABLE_FIELDS if key in response_body}
        wire = canonical_bytes(count_body)
        base = {
            "count_request_utf8_bytes": len(wire),
            "responses_request_utf8_bytes": len(canonical_bytes(response_body)),
            "external_counter_endpoint_configured": bool(self.endpoint),
        }
        if self.endpoint:
            self.external_calls += 1
            request = urllib.request.Request(
                self.endpoint, data=wire,
                headers={"Authorization": "Bearer " + authorization, "Content-Type": "application/json"})
            started = time.monotonic()
            try:
                with self.opener(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read())
                value = payload.get("input_tokens")
                if type(value) is not int or value < 0:
                    raise ValueError("INPUT_TOKEN_COUNT_INVALID")
                return {**base, "input_tokens": value, "kind": "MEASURED_API_COUNT",
                        "method": "POST /v1/responses/input_tokens", "external_call_attempted": True,
                        "external_call_succeeded": True, "external_call_seconds": time.monotonic() - started,
                        "limitations": None}
            except Exception as error:
                failure = {"type": type(error).__name__, "message": str(error)}
                if isinstance(error, urllib.error.HTTPError):
                    failure["http_status"] = error.code
                return self._estimate(base, external_attempted=True, failure=failure,
                                      seconds=time.monotonic() - started)
        return self._estimate(base, external_attempted=False, failure=None, seconds=None)

    def _estimate(self, base, external_attempted, failure, seconds):
        value = estimate_input_tokens(base["responses_request_utf8_bytes"], self.estimate_bytes_per_token)
        return {**base, "input_tokens": value, "kind": "ESTIMATED_NOT_MEASURED",
                "method": f"ceil(responses_request_utf8_bytes/{self.estimate_bytes_per_token})",
                "external_call_attempted": external_attempted, "external_call_succeeded": False,
                "external_call_seconds": seconds, "external_call_failure": failure,
                "limitations": "UTF-8 size proxy is not model tokenization and may over- or under-estimate; the record must never be reported as measured input tokens."}


def request_admission(request_utf8_bytes, input_count, cumulative_actual_total_tokens,
                      output_reserve_tokens, max_request_bytes, total_token_budget):
    if any(type(x) is not int or x < 0 for x in (request_utf8_bytes, input_count,
                                                  cumulative_actual_total_tokens,
                                                  output_reserve_tokens, max_request_bytes,
                                                  total_token_budget)):
        raise ValueError("admission values must be non-negative integers")
    projected = cumulative_actual_total_tokens + input_count + output_reserve_tokens
    reasons = []
    if request_utf8_bytes > max_request_bytes:
        reasons.append("REQUEST_BYTES_CAP")
    if projected > total_token_budget:
        reasons.append("TOKEN_ADMISSION_CAP")
    return {
        "admitted": not reasons,
        "reasons": reasons,
        "request_utf8_bytes": request_utf8_bytes,
        "next_input_tokens_or_estimate": input_count,
        "cumulative_actual_total_tokens": cumulative_actual_total_tokens,
        "output_reserve_tokens": output_reserve_tokens,
        "projected_token_budget_use": projected,
        "max_request_bytes": max_request_bytes,
        "total_token_budget": total_token_budget,
    }
