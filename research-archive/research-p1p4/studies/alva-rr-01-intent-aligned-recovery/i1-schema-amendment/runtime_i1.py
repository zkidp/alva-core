"""Additive strict-schema adapter for RR-01-I1."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BASE_DIR = HERE.parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


BASE = _load("rr01_frozen_runtime", BASE_DIR / "runtime.py")
BUDGET = BASE.BUDGET
CORE_BINARY = BASE.CORE_BINARY
Host = BASE.Host
REPO = BASE.REPO
RR005 = BASE.RR005
canonical = BASE.canonical
save_new = BASE.save_new
sha_bytes = BASE.sha_bytes


def tool_definitions() -> list[dict[str, Any]]:
    common = json.loads((HERE / "COMMON-TOOL-SCHEMAS-I1.json").read_text(encoding="utf-8"))
    descriptions = {
        "revision": "Return the current authoritative source revision.",
        "read": "Read a bounded range of the authoritative ALVA source.",
        "search": "Search literal text in the authoritative ALVA source.",
        "source_edit": "Apply one exact text replacement against the current revision.",
        "recover_operation": "Attempt a supported authorized operation after stale-state recovery.",
        "check": "Run the ordinary ALVA compiler check on the exact revision.",
        "public_test": "Run the public joint-intent and compiler verifier on the exact revision.",
        "finish": "Finish the task at the supplied current revision.",
    }
    return [
        {
            "type": "function",
            "name": row["name"],
            "description": descriptions[row["name"]],
            "parameters": row["input_schema"],
            "strict": True,
        }
        for row in common["tools"]
    ]


def schema_accepts(schema: dict[str, Any], value: Any) -> bool:
    if "anyOf" in schema:
        return sum(schema_accepts(option, value) for option in schema["anyOf"]) == 1
    expected = schema.get("type")
    if expected == "object":
        if not isinstance(value, dict):
            return False
        properties = schema.get("properties", {})
        if any(key not in value for key in schema.get("required", [])):
            return False
        if schema.get("additionalProperties") is False and any(key not in properties for key in value):
            return False
        return all(schema_accepts(properties[key], item) for key, item in value.items() if key in properties)
    if expected == "array":
        return isinstance(value, list) and all(schema_accepts(schema["items"], item) for item in value)
    if expected == "string" and not isinstance(value, str):
        return False
    if expected == "integer" and (not isinstance(value, int) or isinstance(value, bool)):
        return False
    if "const" in schema and value != schema["const"]:
        return False
    if "enum" in schema and value not in schema["enum"]:
        return False
    if expected == "integer" and "minimum" in schema and value < schema["minimum"]:
        return False
    return True


def validate_args(schema: dict[str, Any], raw: Any):
    if schema_accepts(schema, raw):
        return raw, None
    if not isinstance(raw, dict):
        return None, {"code": "INVALID_ARGUMENT_TYPE", "expected": "object"}
    required = schema.get("required", [])
    for key in required:
        if key not in raw:
            return None, {"code": "MISSING_REQUIRED_ARGUMENT", "argument": key}
    allowed = schema.get("properties", {})
    unknown = sorted(set(raw) - set(allowed))
    if unknown:
        return None, {"code": "UNKNOWN_ARGUMENT", "argument": unknown[0]}
    return None, {"code": "INVALID_ARGUMENT_VALUE", "reason": "SCHEMA_DOMAIN_REJECTION"}


class SchemaRoutingPath:
    """Route only the amended schema filename while preserving every RR-00.5 path."""

    def __init__(self, original: Path):
        self.original = original

    def __truediv__(self, name: str) -> Path:
        if name == "COMMON-TOOL-SCHEMAS.json":
            return HERE / "COMMON-TOOL-SCHEMAS-I1.json"
        return self.original / name
