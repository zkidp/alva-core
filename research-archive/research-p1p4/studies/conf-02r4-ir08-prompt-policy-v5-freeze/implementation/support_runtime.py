"""Frozen CONF-01 support generation and common three-arm delivery path."""

from __future__ import annotations

import hashlib
import json
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Mapping

ARMS = ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT")
PAYLOAD_BYTE_CAP = 512
SCHEMA = "alva.conf.support.v1"

CONST_FIELDS = (
    "current_revision", "check_identity", "exit_status", "diagnostic_code",
    "diagnostic_category", "source_path", "location_span", "diagnostic_text",
)
BEHAV_FIELDS = (
    "current_revision", "verifier_identity", "exit_status", "predicate_ids",
    "public_input", "observed_output", "public_expected_relation",
)
FORBIDDEN_FIELDS = frozenset({
    "hidden_acceptance", "hidden_tests", "reference", "gold", "future_state",
    "formal_outcomes", "schedule_seed", "repair_hint", "reference_patch",
    "semantic_navigation", "semantic_mutation", "transaction", "ledger",
})


class SupportInputError(ValueError):
    pass


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def _normalize(value: Any) -> Any:
    if isinstance(value, str):
        value = value.replace("\r\n", "\n").replace("\r", "\n")
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [_normalize(v) for v in value]
    if isinstance(value, (int, bool)) or value is None:
        return value
    raise SupportInputError(f"unsupported value type: {type(value).__name__}")


def _validate_inputs(inputs: Mapping[str, Any], allowed: tuple[str, ...]) -> dict[str, Any]:
    keys = set(inputs)
    forbidden = keys & FORBIDDEN_FIELDS
    if forbidden:
        raise SupportInputError(f"forbidden support input: {sorted(forbidden)}")
    unexpected = keys - set(allowed)
    missing = set(allowed) - keys
    if unexpected or missing:
        raise SupportInputError(
            f"input schema mismatch missing={sorted(missing)} unexpected={sorted(unexpected)}"
        )
    return {key: _normalize(inputs[key]) for key in allowed}


def _body(kind: str, revision: str, data: dict[str, Any], truncated: bool) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "support_type": kind,
        "revision": revision,
        "event": "FIRST_ELIGIBLE_HOST_EVENT",
        "data": data,
        "truncated": truncated,
    }


def _finalize(kind: str, inputs: Mapping[str, Any], allowed: tuple[str, ...]) -> dict[str, Any]:
    data = _validate_inputs(inputs, allowed)
    revision = data["current_revision"]
    if not isinstance(revision, str) or not revision:
        raise SupportInputError("current_revision must be a non-empty string")

    truncated = False
    while True:
        body = _body(kind, revision, data, truncated)
        payload = dict(body)
        payload["payload_sha256"] = hashlib.sha256(canonical_bytes(body)).hexdigest()
        encoded = canonical_bytes(payload)
        if len(encoded) <= PAYLOAD_BYTE_CAP:
            payload["encoded_bytes"] = len(encoded)
            # encoded_bytes is accounting metadata and not part of the delivered bytes.
            return payload

        candidates: list[tuple[int, str, int | None]] = []
        for key, value in data.items():
            if isinstance(value, str) and value:
                candidates.append((len(value.encode("utf-8")), key, None))
            elif isinstance(value, list):
                for index, item in enumerate(value):
                    if isinstance(item, str) and item:
                        candidates.append((len(item.encode("utf-8")), key, index))
        if not candidates:
            raise SupportInputError("fixed payload fields exceed byte cap")
        _, key, index = max(candidates, key=lambda x: (x[0], x[1], -1 if x[2] is None else x[2]))
        if index is None:
            data[key] = data[key][:-1]
        else:
            data[key][index] = data[key][index][:-1]
        truncated = True


def generate_const_support(inputs: Mapping[str, Any]) -> dict[str, Any]:
    return _finalize("CONST_SUPPORT", inputs, CONST_FIELDS)


def generate_behav_support(inputs: Mapping[str, Any]) -> dict[str, Any]:
    return _finalize("BEHAV_SUPPORT", inputs, BEHAV_FIELDS)


def delivered_bytes(payload: Mapping[str, Any]) -> bytes:
    clean = {k: v for k, v in payload.items() if k != "encoded_bytes"}
    return canonical_bytes(clean)


@dataclass
class CommonPathRun:
    arm: str
    provider_requests: int = 0
    support_deliveries: list[dict[str, Any]] = field(default_factory=list)
    pending_payload: dict[str, Any] | None = None
    scalar_statuses: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.arm not in ARMS:
            raise ValueError(f"unknown arm: {self.arm}")

    def accept_mutation_and_check(
        self,
        *,
        revision: str,
        check_pass: bool,
        const_evidence: Mapping[str, Any] | None = None,
        public_verify_pass: bool | None = None,
        behav_evidence: Mapping[str, Any] | None = None,
    ) -> tuple[str, ...]:
        statuses = ["CHECK_PASS" if check_pass else "CHECK_FAIL"]
        if check_pass:
            if public_verify_pass is None:
                raise ValueError("public verifier result required after check PASS")
            statuses.append("PUBLIC_VERIFY_PASS" if public_verify_pass else "PUBLIC_VERIFY_FAIL")
        elif public_verify_pass is not None:
            raise ValueError("public verifier cannot run after check FAIL")
        self.scalar_statuses.extend(statuses)

        if not self.support_deliveries and self.pending_payload is None:
            if self.arm == "CONST_SUPPORT" and not check_pass and const_evidence is not None:
                if const_evidence.get("current_revision") != revision:
                    raise SupportInputError("stale CONST evidence")
                self.pending_payload = generate_const_support(const_evidence)
            elif (
                self.arm == "BEHAV_SUPPORT" and check_pass and not public_verify_pass
                and behav_evidence is not None
            ):
                if behav_evidence.get("current_revision") != revision:
                    raise SupportInputError("stale BEHAV evidence")
                self.pending_payload = generate_behav_support(behav_evidence)
        return tuple(statuses)

    def next_provider_request(self) -> dict[str, Any] | None:
        self.provider_requests += 1
        payload = self.pending_payload
        if payload is not None:
            self.support_deliveries.append(payload)
            self.pending_payload = None
        return payload
