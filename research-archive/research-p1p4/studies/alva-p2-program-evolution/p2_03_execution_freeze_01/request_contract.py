from __future__ import annotations
import hashlib
import json
from pathlib import Path


def canonical_json(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha256(data: bytes):
    return hashlib.sha256(data).hexdigest()


def render_user_message(template, sources):
    parts = []
    for segment in template["segments"]:
        if "literal" in segment:
            parts.append(segment["literal"])
        else:
            name = segment["source"]
            if name not in sources or not isinstance(sources[name], str):
                raise ValueError(f"MISSING_TYPED_REQUEST_SOURCE:{name}")
            parts.append(sources[name])
    return "".join(parts)


def construct_request(config, system_text, developer_text, template, sources, tools):
    user_text = render_user_message(template, sources)
    request = {
        "background": False,
        "input": [
            {"role": "system", "content": system_text},
            {"role": "developer", "content": developer_text},
            {"role": "user", "content": user_text},
        ],
        "max_output_tokens": config["budgets"]["output_tokens"],
        "model": config["model"],
        "parallel_tool_calls": False,
        "reasoning": {"effort": config["reasoning"]},
        "store": False,
        "stream": False,
        "tools": tools,
        "truncation": "disabled",
    }
    raw = canonical_json(request)
    lowered = raw.lower()
    for forbidden in (b'"arm"', b'"policy"', b"hidden evaluator", b"reference transition", b"gold repair"):
        if forbidden in lowered:
            raise ValueError(f"MODEL_VISIBLE_FORBIDDEN:{forbidden.decode(errors='replace')}")
    return raw


def seal_request(directory: Path, request_id: str, raw: bytes):
    directory.mkdir(parents=True, exist_ok=True)
    request_path = directory / f"{request_id}.request.json"
    seal_path = directory / f"{request_id}.seal.json"
    request_path.write_bytes(raw)
    seal = {"bytes": len(raw), "request_file": request_path.name, "request_id": request_id,
            "sha256": sha256(raw), "status": "SEALED_BEFORE_PROVIDER_ADMISSION"}
    seal_path.write_bytes(canonical_json(seal))
    return request_path, seal_path


def provider_request_admission(request_path: Path, seal_path: Path, *, prior_reported_tokens: int,
                               provider_requests_started: int, elapsed_seconds: float, config):
    if not request_path.is_file() or not seal_path.is_file():
        return {"allowed": False, "reason": "REQUEST_NOT_SEALED"}
    raw = request_path.read_bytes()
    seal = json.loads(seal_path.read_text(encoding="utf-8"))
    if seal.get("status") != "SEALED_BEFORE_PROVIDER_ADMISSION" or seal.get("sha256") != sha256(raw) or seal.get("bytes") != len(raw):
        return {"allowed": False, "reason": "REQUEST_SEAL_MISMATCH"}
    budgets = config["budgets"]
    if provider_requests_started >= budgets["provider_requests"]:
        return {"allowed": False, "reason": "PROVIDER_REQUEST_LIMIT"}
    if prior_reported_tokens >= budgets["prior_reported_total_tokens_admission"]:
        return {"allowed": False, "reason": "PRIOR_REPORTED_TOKEN_ADMISSION_LIMIT"}
    if elapsed_seconds >= budgets["wall_seconds"]:
        return {"allowed": False, "reason": "WALL_LIMIT"}
    return {"allowed": True, "reason": "SEALED_AND_ADMITTED"}


def completed_response_actions_dispatchable(response_status: str):
    return response_status == "COMPLETED"
