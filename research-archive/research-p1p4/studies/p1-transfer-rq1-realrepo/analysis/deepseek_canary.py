"""Non-scientific DeepSeek tool-loop availability canary.

The API key is read only from DEEPSEEK_API_KEY. Raw request/response evidence is
written beneath P1_TRANSFER_PRIVATE_ROOT and is never intended for Git.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


MODEL = "deepseek-flash"
BASE_URL = "https://api.deepseek.com"
ENDPOINT = f"{BASE_URL}/chat/completions"
TOOL = {
    "type": "function",
    "function": {
        "name": "multiply",
        "description": "Multiply two integers in this non-scientific canary.",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "integer"},
                "b": {"type": "integer"},
            },
            "required": ["a", "b"],
            "additionalProperties": False,
        },
    },
}


def canonical_bytes(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def post(api_key: str, payload: dict[str, object]) -> tuple[dict[str, object], bytes, bytes, dict[str, str]]:
    body = canonical_bytes(payload)
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "alva-p1-transfer-deepseek-canary/1",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            raw = response.read()
            headers = {key.lower(): value for key, value in response.headers.items()}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        raise RuntimeError(f"HTTP_{exc.code}:{raw[:2000].decode('utf-8', errors='replace')}") from exc
    decoded = json.loads(raw)
    if not isinstance(decoded, dict):
        raise RuntimeError("NON_OBJECT_RESPONSE")
    return decoded, body, raw, headers


def usage_view(response: dict[str, object]) -> dict[str, object]:
    usage = response.get("usage")
    return usage if isinstance(usage, dict) else {"available": False}


def main() -> int:
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        print(json.dumps({"status": "HOLD", "terminal": "TRANSFER_DEEPSEEK_CREDENTIAL_UNAVAILABLE"}))
        return 2
    private_root_text = os.environ.get("P1_TRANSFER_PRIVATE_ROOT", "")
    if not private_root_text:
        print(json.dumps({"status": "HOLD", "terminal": "PRIVATE_ARCHIVE_ROOT_UNSET"}))
        return 2
    private_root = Path(private_root_text).resolve()
    private_root.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("deepseek-canary-%Y%m%dT%H%M%SZ")
    run_dir = private_root / run_id
    run_dir.mkdir(parents=False, exist_ok=False)

    messages: list[dict[str, object]] = [
        {
            "role": "system",
            "content": "This is a provider compatibility canary. Use the multiply tool exactly once, then report its result.",
        },
        {"role": "user", "content": "Use multiply with a=6 and b=7."},
    ]
    payload1: dict[str, object] = {
        "model": MODEL,
        "messages": messages,
        "tools": [TOOL],
        "reasoning_effort": "high",
        "thinking": {"type": "enabled"},
        "max_tokens": 2048,
        "stream": False,
    }
    started = time.time()
    response1, request1, raw1, headers1 = post(api_key, payload1)
    choice1 = response1.get("choices")
    if not isinstance(choice1, list) or not choice1 or not isinstance(choice1[0], dict):
        raise RuntimeError("MISSING_FIRST_CHOICE")
    message1 = choice1[0].get("message")
    if not isinstance(message1, dict):
        raise RuntimeError("MISSING_FIRST_MESSAGE")
    tool_calls = message1.get("tool_calls")
    if not isinstance(tool_calls, list) or len(tool_calls) != 1 or not isinstance(tool_calls[0], dict):
        raise RuntimeError("EXPECTED_EXACTLY_ONE_TOOL_CALL")
    tool_call = tool_calls[0]
    function = tool_call.get("function")
    if not isinstance(function, dict) or function.get("name") != "multiply":
        raise RuntimeError("WRONG_TOOL_CALL")
    arguments_text = function.get("arguments")
    if not isinstance(arguments_text, str):
        raise RuntimeError("TOOL_ARGUMENTS_NOT_STRING")
    arguments = json.loads(arguments_text)
    if arguments != {"a": 6, "b": 7}:
        raise RuntimeError(f"TOOL_ARGUMENT_MISMATCH:{arguments!r}")
    call_id = tool_call.get("id")
    if not isinstance(call_id, str) or not call_id:
        raise RuntimeError("MISSING_TOOL_CALL_ID")

    messages.append(message1)
    messages.append({"role": "tool", "tool_call_id": call_id, "content": "42"})
    payload2: dict[str, object] = {
        "model": MODEL,
        "messages": messages,
        "tools": [TOOL],
        "reasoning_effort": "high",
        "thinking": {"type": "enabled"},
        "max_tokens": 2048,
        "stream": False,
    }
    response2, request2, raw2, headers2 = post(api_key, payload2)
    choice2 = response2.get("choices")
    if not isinstance(choice2, list) or not choice2 or not isinstance(choice2[0], dict):
        raise RuntimeError("MISSING_SECOND_CHOICE")
    message2 = choice2[0].get("message")
    if not isinstance(message2, dict) or "42" not in str(message2.get("content", "")):
        raise RuntimeError("TOOL_RESULT_NOT_IN_FINAL_CONTENT")

    files = {
        "request-1.json": request1,
        "response-1.json": raw1,
        "request-2.json": request2,
        "response-2.json": raw2,
    }
    for name, data in files.items():
        (run_dir / name).write_bytes(data)

    model_returned = response2.get("model") or response1.get("model")
    report = {
        "schema": "alva.p1transfer.deepseek-canary.v1",
        "status": "PASS",
        "scientific": False,
        "formal_task_used": False,
        "provider": "DeepSeek",
        "requested_model": MODEL,
        "returned_model": model_returned,
        "base_url": BASE_URL,
        "thinking": "enabled",
        "reasoning_effort": "high",
        "authentication": "PASS",
        "request_acceptance": "PASS",
        "tool_call": "PASS",
        "multi_turn_tool_result": "PASS",
        "json_argument_integrity": "PASS",
        "usage_accounting": "PASS" if isinstance(response1.get("usage"), dict) and isinstance(response2.get("usage"), dict) else "FAIL",
        "cached_token_accounting": "EXPOSED" if "prompt_cache_hit_tokens" in json.dumps([response1.get("usage"), response2.get("usage")]) else "NOT_EXPOSED",
        "max_output_handling": "ACCEPTED_2048",
        "elapsed_seconds": round(time.time() - started, 3),
        "usage": [usage_view(response1), usage_view(response2)],
        "response_ids": [response1.get("id"), response2.get("id")],
        "request_ids": [headers1.get("x-request-id"), headers2.get("x-request-id")],
        "private_run_id": run_id,
        "private_artifacts": {name: {"bytes": len(data), "sha256": sha256_bytes(data)} for name, data in files.items()},
        "credential_persisted": False,
        "provider_calls": 2,
    }
    report_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("DEEPSEEK-CANARY.json")
    report_path.write_bytes(canonical_bytes(report))
    print(json.dumps({"status": "PASS", "returned_model": model_returned, "provider_calls": 2, "report": str(report_path)}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "FAIL", "error_type": type(exc).__name__, "error": str(exc)[:2000]}))
        raise
