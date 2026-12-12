#!/usr/bin/env python3
"""Fail-closed provider token accounting for SS2."""

from __future__ import annotations

import hashlib
import json
from typing import Any


class AccountingHold(ValueError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def integer(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise AccountingHold(f"HOLD_SS2_INVALID_PROVIDER_USAGE:{field}")
    return value


def normalize_usage(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise AccountingHold("HOLD_SS2_INVALID_PROVIDER_USAGE:not_object")
    if any(field not in raw for field in ("input_tokens", "output_tokens", "total_tokens")):
        raise AccountingHold("HOLD_SS2_PRIMARY_TOKEN_MISSINGNESS")
    input_tokens = integer(raw["input_tokens"], "input_tokens")
    output_tokens = integer(raw["output_tokens"], "output_tokens")
    total_tokens = integer(raw["total_tokens"], "total_tokens")
    input_details = raw.get("input_tokens_details") or {}
    output_details = raw.get("output_tokens_details") or {}
    if not isinstance(input_details, dict) or not isinstance(output_details, dict):
        raise AccountingHold("HOLD_SS2_INVALID_PROVIDER_USAGE:details")
    cached = integer(input_details.get("cached_tokens", 0), "cached_tokens")
    reasoning = integer(output_details.get("reasoning_tokens", 0), "reasoning_tokens")
    if cached > input_tokens or reasoning > output_tokens or total_tokens != input_tokens + output_tokens:
        raise AccountingHold("HOLD_SS2_PROVIDER_USAGE_INCONSISTENT")
    return {
        "accounting_profile": "openai-responses-usage-v1",
        "input_tokens": input_tokens,
        "cached_input_tokens": cached,
        "non_cached_input_tokens": input_tokens - cached,
        "output_tokens": output_tokens,
        "reasoning_tokens": reasoning,
        "provider_total_tokens": total_tokens,
        "total_construction": "PROVIDER_REPORTED_NO_REASONING_DOUBLE_COUNT",
        "provider_usage_raw_sha256": hashlib.sha256(canonical(raw)).hexdigest(),
    }
