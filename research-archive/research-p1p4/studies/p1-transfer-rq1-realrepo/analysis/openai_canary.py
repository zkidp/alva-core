"""Non-scientific OpenAI Responses tool-loop availability canary."""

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


MODEL = "gpt-5.6-luna"
ENDPOINT = "https://api.openai.com/v1/responses"
TOOL = {
    "type": "function",
    "name": "multiply",
    "description": "Multiply two integers in this non-scientific canary.",
    "parameters": {
        "type": "object",
        "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
        "required": ["a", "b"],
        "additionalProperties": False,
    },
    "strict": True,
}


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def post(key: str, payload: dict[str, object]) -> tuple[dict[str, object], bytes, bytes, dict[str, str]]:
    body = canonical(payload)
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            raw = response.read()
            headers = {k.lower(): v for k, v in response.headers.items()}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        raise RuntimeError(f"HTTP_{exc.code}:{raw[:2000].decode(errors='replace')}") from exc
    decoded = json.loads(raw)
    if not isinstance(decoded, dict):
        raise RuntimeError("NON_OBJECT_RESPONSE")
    return decoded, body, raw, headers


def usage(response: dict[str, object]) -> dict[str, object]:
    value = response.get("usage")
    return value if isinstance(value, dict) else {"available": False}


def main() -> int:
    key = os.environ.get("OPENAI_API_KEY", "")
    private_text = os.environ.get("P1_TRANSFER_PRIVATE_ROOT", "")
    if not key:
        print(json.dumps({"status": "HOLD", "terminal": "TRANSFER_OPENAI_CREDENTIAL_UNAVAILABLE"}))
        return 2
    if not private_text:
        print(json.dumps({"status": "HOLD", "terminal": "PRIVATE_ARCHIVE_ROOT_UNSET"}))
        return 2
    root = Path(private_text).resolve()
    root.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("openai-canary-%Y%m%dT%H%M%SZ")
    run_dir = root / run_id
    run_dir.mkdir(exist_ok=False)
    input_items: list[dict[str, object]] = [
        {"role": "user", "content": [{"type": "input_text", "text": "Use multiply with a=6 and b=7, then report its result."}]}
    ]
    payload1: dict[str, object] = {
        "model": MODEL,
        "instructions": "This is a provider compatibility canary. Use the supplied tool exactly once.",
        "input": input_items,
        "tools": [TOOL],
        "tool_choice": "required",
        "parallel_tool_calls": False,
        "reasoning": {"effort": "high"},
        "max_output_tokens": 2048,
        "store": False,
        "stream": False,
    }
    started = time.time()
    response1, request1, raw1, headers1 = post(key, payload1)
    calls = [item for item in response1.get("output", []) if isinstance(item, dict) and item.get("type") == "function_call"]
    if len(calls) != 1 or calls[0].get("name") != "multiply":
        raise RuntimeError("EXPECTED_EXACTLY_ONE_MULTIPLY_CALL")
    args = json.loads(str(calls[0].get("arguments", "")))
    if args != {"a": 6, "b": 7}:
        raise RuntimeError(f"TOOL_ARGUMENT_MISMATCH:{args!r}")
    call_id = calls[0].get("call_id")
    if not isinstance(call_id, str) or not call_id:
        raise RuntimeError("MISSING_CALL_ID")
    input_items.extend(response1.get("output", []))
    input_items.append({"type": "function_call_output", "call_id": call_id, "output": "42"})
    payload2: dict[str, object] = {
        "model": MODEL,
        "instructions": "This is a provider compatibility canary. Report the supplied tool result.",
        "input": input_items,
        "tools": [TOOL],
        "tool_choice": "auto",
        "parallel_tool_calls": False,
        "reasoning": {"effort": "high"},
        "max_output_tokens": 2048,
        "store": False,
        "stream": False,
    }
    response2, request2, raw2, headers2 = post(key, payload2)
    text = " ".join(
        str(content.get("text", ""))
        for item in response2.get("output", [])
        if isinstance(item, dict) and item.get("type") == "message"
        for content in item.get("content", [])
        if isinstance(content, dict)
    )
    if "42" not in text:
        raise RuntimeError("TOOL_RESULT_NOT_IN_FINAL_CONTENT")
    files = {"request-1.json": request1, "response-1.json": raw1, "request-2.json": request2, "response-2.json": raw2}
    for name, data in files.items():
        (run_dir / name).write_bytes(data)
    report = {
        "schema": "alva.p1transfer.openai-canary.v1",
        "status": "PASS",
        "scientific": False,
        "formal_task_used": False,
        "provider": "OpenAI",
        "requested_model": MODEL,
        "returned_model": response2.get("model") or response1.get("model"),
        "reasoning_effort": "high",
        "authentication": "PASS",
        "request_acceptance": "PASS",
        "tool_call": "PASS",
        "multi_turn_tool_result": "PASS",
        "json_argument_integrity": "PASS",
        "usage_accounting": "PASS" if isinstance(response1.get("usage"), dict) and isinstance(response2.get("usage"), dict) else "FAIL",
        "elapsed_seconds": round(time.time() - started, 3),
        "usage": [usage(response1), usage(response2)],
        "response_ids": [response1.get("id"), response2.get("id")],
        "request_ids": [headers1.get("x-request-id"), headers2.get("x-request-id")],
        "private_run_id": run_id,
        "private_artifacts": {name: {"bytes": len(data), "sha256": sha(data)} for name, data in files.items()},
        "credential_persisted": False,
        "provider_calls": 2,
    }
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("OPENAI-CANARY.json")
    target.write_bytes(canonical(report))
    print(json.dumps({"status": "PASS", "returned_model": report["returned_model"], "provider_calls": 2, "report": str(target)}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "FAIL", "error_type": type(exc).__name__, "error": str(exc)[:2000]}))
        raise
