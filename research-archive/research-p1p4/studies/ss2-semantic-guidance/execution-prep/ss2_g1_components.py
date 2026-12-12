#!/usr/bin/env python3
"""Frozen SS2 diagnostic serializers and read-only repair-closure generator."""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any


ATOM_KINDS = frozenset({"type", "effect", "contract", "dependency", "constraint"})
DIAGNOSTIC_KEYS = frozenset({"diagnostic_code", "cause", "affected_entity", "location", "facts"})
ALLOWED_GENERATOR_INPUTS = frozenset({"program_state", "compiler_graphs", "diagnostic", "public_config"})
FORBIDDEN_GENERATOR_INPUTS = frozenset({
    "task_correctness_oracle", "mechanical_impact_oracle", "gold", "reference",
    "verifier", "task_hidden_structure", "pilot_outcomes", "formal_outcomes",
    "schedule_seed", "wrong_variants", "model_transcript", "arm_label",
})
REPAIR_CLOSURE_KEYS = frozenset({
    "root_cause", "affected_sites", "dependency_order", "estimated_propagation_scope"
})


class G1Hold(ValueError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha256(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def validate_diagnostic(value: dict[str, Any]) -> None:
    if not isinstance(value, dict) or set(value) != DIAGNOSTIC_KEYS:
        raise G1Hold("HOLD_SS2_DIAGNOSTIC_SCHEMA")
    if not all(isinstance(value[key], str) and value[key] for key in ("diagnostic_code", "cause", "affected_entity")):
        raise G1Hold("HOLD_SS2_DIAGNOSTIC_SCHEMA")
    location = value["location"]
    if not isinstance(location, dict) or set(location) != {"module", "span"} or not all(isinstance(v, str) and v for v in location.values()):
        raise G1Hold("HOLD_SS2_DIAGNOSTIC_LOCATION")
    if not isinstance(value["facts"], list):
        raise G1Hold("HOLD_SS2_DIAGNOSTIC_FACTS")
    for fact in value["facts"]:
        if not isinstance(fact, dict) or set(fact) != {"kind", "subject", "value"}:
            raise G1Hold("HOLD_SS2_DIAGNOSTIC_FACT")
        if fact["kind"] not in ATOM_KINDS or not all(isinstance(fact[k], str) and fact[k] for k in ("subject", "value")):
            raise G1Hold("HOLD_SS2_DIAGNOSTIC_FACT")


def normalized_atom_multiset(value: dict[str, Any]) -> bytes:
    validate_diagnostic(value)
    atoms = [
        ["diagnostic_code", "", value["diagnostic_code"]],
        ["cause", "", value["cause"]],
        ["affected_entity", "", value["affected_entity"]],
        ["location", value["location"]["module"], value["location"]["span"]],
    ]
    atoms.extend([[fact["kind"], fact["subject"], fact["value"]] for fact in value["facts"]])
    return canonical(sorted(atoms))


def serialize_plain(value: dict[str, Any]) -> str:
    validate_diagnostic(value)
    lines = [
        "diagnostic_code=" + json.dumps(value["diagnostic_code"], ensure_ascii=False),
        "cause=" + json.dumps(value["cause"], ensure_ascii=False),
        "affected_entity=" + json.dumps(value["affected_entity"], ensure_ascii=False),
        "location.module=" + json.dumps(value["location"]["module"], ensure_ascii=False),
        "location.span=" + json.dumps(value["location"]["span"], ensure_ascii=False),
    ]
    lines.extend("fact=" + json.dumps([f["kind"], f["subject"], f["value"]], ensure_ascii=False, separators=(",", ":")) for f in value["facts"])
    return "\n".join(lines) + "\n"


def parse_plain(text: str) -> dict[str, Any]:
    scalar: dict[str, str] = {}
    facts = []
    for line in text.splitlines():
        if "=" not in line:
            raise G1Hold("HOLD_SS2_PLAIN_PARSE")
        key, raw = line.split("=", 1)
        if key == "fact":
            triple = json.loads(raw)
            if not isinstance(triple, list) or len(triple) != 3:
                raise G1Hold("HOLD_SS2_PLAIN_PARSE")
            facts.append({"kind": triple[0], "subject": triple[1], "value": triple[2]})
        elif key in scalar:
            raise G1Hold("HOLD_SS2_PLAIN_DUPLICATE")
        else:
            scalar[key] = json.loads(raw)
    value = {
        "diagnostic_code": scalar.get("diagnostic_code"), "cause": scalar.get("cause"),
        "affected_entity": scalar.get("affected_entity"),
        "location": {"module": scalar.get("location.module"), "span": scalar.get("location.span")},
        "facts": facts,
    }
    validate_diagnostic(value)
    return value


def serialize_structured(value: dict[str, Any]) -> bytes:
    validate_diagnostic(value)
    return canonical(value)


def parse_structured(payload: bytes | str) -> dict[str, Any]:
    value = json.loads(payload)
    validate_diagnostic(value)
    return value


def generate_repair_closure(inputs: dict[str, Any], access_log: list[dict[str, str]]) -> dict[str, Any]:
    """Generate observational closure from allow-listed compiler state only."""
    unexpected = set(inputs) - ALLOWED_GENERATOR_INPUTS
    if unexpected:
        for key in sorted(unexpected):
            access_log.append({"input": key, "decision": "DENY"})
        raise G1Hold("HOLD_SS2_REPAIR_CLOSURE_FORBIDDEN_INPUT")
    missing = ALLOWED_GENERATOR_INPUTS - set(inputs)
    if missing:
        raise G1Hold("HOLD_SS2_REPAIR_CLOSURE_MISSING_INPUT")
    before = canonical(inputs)
    for key in sorted(ALLOWED_GENERATOR_INPUTS):
        access_log.append({"input": key, "decision": "ALLOW"})
    diagnostic = copy.deepcopy(inputs["diagnostic"])
    validate_diagnostic(diagnostic)
    edges = inputs["compiler_graphs"].get("edges", [])
    sites = []
    for edge in edges:
        if set(edge) != {"source", "target_entity", "target_location", "graph_rule", "obligation"}:
            raise G1Hold("HOLD_SS2_INVALID_COMPILER_EDGE")
        sites.append({
            "entity": edge["target_entity"], "location": edge["target_location"],
            "obligation": edge["obligation"],
            "evidence": {"graph_rule": edge["graph_rule"], "source_entity": edge["source"]},
        })
    sites.sort(key=lambda item: (item["location"], item["entity"], item["obligation"]))
    closure = {
        "root_cause": diagnostic["cause"],
        "affected_sites": sites,
        "dependency_order": [site["entity"] for site in sites],
        "estimated_propagation_scope": {"site_count": len(sites), "module_count": len({site["location"].split(":", 1)[0] for site in sites})},
    }
    if set(closure) != REPAIR_CLOSURE_KEYS or canonical(inputs) != before:
        raise G1Hold("HOLD_SS2_REPAIR_CLOSURE_CONTRACT")
    return closure


def serialize_repair_payload(diagnostic: dict[str, Any], generator_inputs: dict[str, Any], access_log: list[dict[str, str]]) -> bytes:
    validate_diagnostic(diagnostic)
    if generator_inputs.get("diagnostic") != diagnostic:
        raise G1Hold("HOLD_SS2_REPAIR_DIAGNOSTIC_IDENTITY")
    return canonical({"diagnostic": diagnostic, "repair_closure": generate_repair_closure(generator_inputs, access_log)})
