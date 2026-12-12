"""DeepSeek Flash Chat Completions transport for the SCALE controller."""
from base64 import b64encode
from http.client import HTTPSConnection
import json
import os
import queue
import threading

from scheduler import WaveHold, digest, wire


MODEL = "deepseek-flash"
MAX_REPLY = 8 * 1024**2
CONFIG = {"model": MODEL, "thinking": {"type": "enabled"}, "reasoning_effort": "low",
          "stream": False}


def normalize(response):
    if not isinstance(response, dict) or response.get("model") != MODEL:
        raise WaveHold("DEEPSEEK_REPORTED_MODEL_MISMATCH")
    choices = response.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        raise WaveHold("DEEPSEEK_RESPONSE_ENVELOPE")
    if not isinstance(response.get("id"), str) or not response["id"]:
        raise WaveHold("DEEPSEEK_RESPONSE_ID_MISSING")
    choice = choices[0]
    reason = choice.get("finish_reason")
    message = choice.get("message")
    status = {"tool_calls": "completed", "stop": "completed", "length": "incomplete",
              "content_filter": "incomplete", "aborted": "incomplete"}.get(reason, "failed")
    if status == "completed":
        if (not isinstance(message, dict) or message.get("role") != "assistant"
                or not isinstance(message.get("reasoning_content"), str)):
            raise WaveHold("DEEPSEEK_ASSISTANT_CONTINUATION_INVALID")
        calls = message.get("tool_calls")
        if (calls is not None and not isinstance(calls, list)) or (bool(calls) != (reason == "tool_calls")):
            raise WaveHold("DEEPSEEK_FINISH_REASON_INCONSISTENT")
        if calls is None:
            message = {k: v for k, v in message.items() if k != "tool_calls"}
    reported = response.get("usage")
    normalized = None
    if isinstance(reported, dict):
        inputs = reported.get("prompt_tokens_details") or {}
        outputs = reported.get("completion_tokens_details") or {}
        if not isinstance(inputs, dict) or not isinstance(outputs, dict):
            raise WaveHold("DEEPSEEK_USAGE_DETAILS_INVALID")
        normalized = {
            "input_tokens": reported.get("prompt_tokens"),
            "output_tokens": reported.get("completion_tokens"),
            "total_tokens": reported.get("total_tokens"),
            "cached_input_tokens": reported.get("prompt_cache_hit_tokens", inputs.get("cached_tokens")),
            "reasoning_output_tokens": outputs.get("reasoning_tokens"),
        }
    return {"id": response["id"], "model": response["model"], "status": status,
            "finish_reason": reason, "message": message, "usage": normalized}


class DeepSeekHTTP:
    def __init__(self, *, timeout=90, connection=HTTPSConnection):
        self.key = os.environ.get("DEEPSEEK_API_KEY")
        if not self.key:
            raise WaveHold("DEEPSEEK_API_KEY_UNAVAILABLE")
        self.timeout = timeout
        self.connection = connection

    def wire_request(self, request):
        supported = {"messages", "tools", "max_tokens", "parallel_tool_calls", *CONFIG}
        if request.keys() - supported or any(request.get(k) != v for k, v in CONFIG.items()):
            raise WaveHold("DEEPSEEK_REQUEST_CONFIG_MISMATCH")
        # Chat Completions does not advertise this OpenAI option. The
        # scheduler still dispatches serially and halts stale action tails.
        return wire({key: value for key, value in request.items() if key != "parallel_tool_calls"})

    def perform(self, data, remaining, record):
        timeout = min(self.timeout, remaining)
        if timeout <= 0:
            raise WaveHold("DEEPSEEK_DEADLINE_BEFORE_POST")
        result = queue.Queue()

        def post():
            try:
                # One direct POST to the official host. In particular, no
                # credential follows redirects and no attempt is retried.
                connection = self.connection("api.deepseek.com", timeout=timeout)
                try:
                    connection.request("POST", "/chat/completions", data,
                                       {"Authorization": "Bearer " + self.key,
                                        "Content-Type": "application/json"})
                    response = connection.getresponse()
                    result.put((response.status, response.read(MAX_REPLY + 1)))
                finally:
                    connection.close()
            except Exception as exc:
                result.put((None, type(exc).__name__))

        worker = threading.Thread(target=post, daemon=True)
        worker.start()
        try:
            status, payload = result.get(timeout=timeout)
        except queue.Empty:
            raise WaveHold("DEEPSEEK_DEADLINE_TERMINATION_UNCONFIRMED") from None
        if status is None:
            raise WaveHold("DEEPSEEK_TRANSPORT_OUTCOME_UNKNOWN_" + payload)
        record("provider_http_response", http_status=status, byte_count=len(payload),
               sha256=digest(payload), bytes_base64=b64encode(payload).decode(),
               read_cap_exceeded=len(payload) > MAX_REPLY)
        if status != 200:
            raise WaveHold(f"DEEPSEEK_HTTP_{status}")
        if len(payload) > MAX_REPLY:
            raise WaveHold("DEEPSEEK_RESPONSE_CAP_EXCEEDED")
        try:
            response = json.loads(payload)
        except (ValueError, UnicodeError):
            raise WaveHold("DEEPSEEK_RESPONSE_NOT_JSON") from None
        return normalize(response)
