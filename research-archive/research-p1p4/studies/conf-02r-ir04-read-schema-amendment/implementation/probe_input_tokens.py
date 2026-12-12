"""IR04 non-generation compatibility probes for POST /responses/input_tokens."""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from contract_engine import canonical
from provider_contract import MODEL, TOOLS, build, counter_body

ENDPOINT = "https://api.openai.com/v1/responses/input_tokens"
SYNTHETIC_TEXT = "IR04 synthetic non-calibration compatibility probe. Do not solve a task."


def sanitized_error(status: int, headers, payload: bytes) -> dict:
    try:
        parsed = json.loads(payload)
        error = parsed.get("error", {}) if isinstance(parsed, dict) else {}
    except Exception:
        error = {}
    return {
        "http_status": status,
        "error.type": error.get("type"),
        "error.code": error.get("code"),
        "error.param": error.get("param"),
        "error.message": error.get("message"),
        "request_id": headers.get("x-request-id") if headers else None,
    }


def call(label: str, body: dict, key: str) -> dict:
    request = urllib.request.Request(
        ENDPOINT,
        data=canonical(body),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.loads(response.read())
            result = {
                "probe": label,
                "http_status": response.status,
                "object": payload.get("object"),
                "input_tokens": payload.get("input_tokens"),
                "request_id": response.headers.get("x-request-id"),
            }
    except urllib.error.HTTPError as exc:
        result = {"probe": label, **sanitized_error(exc.code, exc.headers, exc.read())}
    except Exception as exc:
        result = {
            "probe": label,
            "http_status": None,
            "error.type": type(exc).__name__,
            "error.code": None,
            "error.param": None,
            "error.message": str(exc),
            "request_id": None,
        }
    result["valid_response_contract"] = (
        result.get("http_status") == 200
        and result.get("object") == "response.input_tokens"
        and isinstance(result.get("input_tokens"), int)
        and result["input_tokens"] >= 0
    )
    return result


def synthetic_package() -> dict:
    return {
        "public_task": "Synthetic non-calibration contract compatibility input.",
        "initial_source_tree": {
            "alva.toml": "[package]\nname = \"ir04_synthetic\"\n",
            "src/logic.alva": "(module (name Synthetic) (fn value (params) (returns Int) (body (int 0))))\n",
        },
    }


def main(output: Path) -> int:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is not provisioned")
    read_tool = next(tool for tool in TOOLS if tool["name"] == "read")
    probes = [
        call("A_MINIMAL_LUNA", {"model": MODEL, "input": SYNTHETIC_TEXT}, key),
        call("B_AMENDED_READ_ONLY", {"model": MODEL, "input": SYNTHETIC_TEXT, "tools": [read_tool]}, key),
        call("C_ALL_SEVEN_TOOLS", {"model": MODEL, "input": SYNTHETIC_TEXT, "tools": TOOLS}, key),
        call("D_FULL_FROZEN_SYNTHETIC_CONTRACT", counter_body(build(synthetic_package())), key),
    ]
    status = "PASS" if all(row["valid_response_contract"] for row in probes) else "HOLD_CONF_02R_IR04_API_COMPATIBILITY_FAILED"
    result = {
        "schema": "alva.conf-02r-ir04.api-compatibility-probes.v1",
        "status": status,
        "endpoint": "POST /v1/responses/input_tokens",
        "content_class": "NON_CALIBRATION_SYNTHETIC",
        "probes": probes,
        "live_input_token_probe_calls": len(probes),
        "provider_generation_requests": 0,
        "calibration_slots": 0,
        "fallback_counter": False,
    }
    output.write_bytes(canonical(result) + b"\n")
    print(json.dumps({"status": status, "http": [row.get("http_status") for row in probes]}))
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(main(args.output))
