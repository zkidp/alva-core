#!/usr/bin/env python3
"""Generate SS2 G1 schemas, zero-model rehearsal payloads, and audit evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ss2_accounting_adapter import AccountingHold, normalize_usage
from ss2_execution_harness import HarnessHold, arm_contract, prepare_payload, transactional_text_patch
from ss2_g1_components import (
    ALLOWED_GENERATOR_INPUTS, FORBIDDEN_GENERATOR_INPUTS, G1Hold,
    REPAIR_CLOSURE_KEYS, canonical, generate_repair_closure,
    normalized_atom_multiset, parse_plain, parse_structured, serialize_plain,
    serialize_repair_payload, serialize_structured,
)


ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent
G1 = ROOT / "g1"
CORE_COMMIT = "c4bcfb8c092a2e54736b7d7955a63e5dc2d72566"
SOURCE_SHA = "16c7f6b4561c66b6cd9eed0a2139198373d676f16d27f6b8610bf8e8e8915ebd"
BINARY_SHA = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
BINARY_VERSION = "alva 0.14.1-preview.2"


def dump(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def diagnostics() -> list[dict]:
    kinds = ["type", "effect", "contract", "dependency", "constraint"]
    values = []
    for index in range(1, 13):
        kind = kinds[(index - 1) % len(kinds)]
        diagnostic = {
            "diagnostic_code": f"SS2-G1-D{index:03d}",
            "cause": f"compiler-observed {kind} inconsistency {index}",
            "affected_entity": f"module_{index}.entity_{index}",
            "location": {"module": f"module_{index}", "span": f"{index}:1-{index}:12"},
            "facts": [
                {"kind": kind, "subject": f"entity_{index}", "value": f"required_state_{index}"},
                {"kind": "dependency", "subject": f"entity_{index}", "value": f"dependent_{index}_a"},
            ],
        }
        edges = []
        for offset in range(1, 1 + (index % 3 or 3)):
            edges.append({
                "source": diagnostic["affected_entity"],
                "target_entity": f"module_{index + offset}.dependent_{index}_{offset}",
                "target_location": f"module_{index + offset}:{10 + offset}:1-{10 + offset}:8",
                "graph_rule": ["caller", "type-dependent", "contract-dependent"][offset - 1],
                "obligation": f"reconcile compiler-visible {kind} dependency {offset}",
            })
        values.append({
            "diagnostic_id": f"SS2-G1-D{index:03d}", "diagnostic": diagnostic,
            "program_state": {"air_revision": f"g1-rehearsal-{index:03d}", "read_only": True},
            "compiler_graphs": {"edges": edges},
            "public_config": {"diagnostic_level": "full", "deterministic": True},
        })
    return values


def schemas() -> None:
    dump(G1 / "SS2-PLAIN-SERIALIZER-SCHEMA.json", {
        "schema_version": "ss2-plain-serializer-v1", "status": "FROZEN",
        "source_object": "SS2-DIAGNOSTIC-ATOM-SCHEMA.json", "encoding": "UTF-8 LF",
        "ordered_records": ["diagnostic_code", "cause", "affected_entity", "location.module", "location.span", "fact*"],
        "fact_payload": "JSON array [kind,subject,value]", "round_trip_required": True,
    })
    dump(G1 / "SS2-STRUCTURED-EQUIVALENT-SERIALIZER-SCHEMA.json", {
        "schema_version": "ss2-structured-equivalent-serializer-v1", "status": "FROZEN",
        "source_object": "SS2-DIAGNOSTIC-ATOM-SCHEMA.json", "encoding": "canonical UTF-8 JSON",
        "key_order": "lexicographic", "separators": [",", ":"], "round_trip_required": True,
    })
    dump(G1 / "SS2-REPAIR-CLOSURE-SCHEMA.json", {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "title": "SS2 repair closure v1",
        "type": "object", "additionalProperties": False,
        "required": sorted(REPAIR_CLOSURE_KEYS),
        "properties": {
            "root_cause": {"type": "string"},
            "affected_sites": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["entity", "location", "obligation", "evidence"], "properties": {"entity": {"type": "string"}, "location": {"type": "string"}, "obligation": {"type": "string"}, "evidence": {"type": "object"}}}},
            "dependency_order": {"type": "array", "items": {"type": "string"}},
            "estimated_propagation_scope": {"type": "object", "additionalProperties": False, "required": ["site_count", "module_count"], "properties": {"site_count": {"type": "integer", "minimum": 0}, "module_count": {"type": "integer", "minimum": 0}}},
        },
        "forbidden_content": ["completed patch", "literal replacement text", "hidden reference", "verifier result", "arm-specific task hint", "automatic mutation"],
    })
    dump(G1 / "SS2-REPAIR-CLOSURE-ALLOWED-INPUT-MANIFEST.json", {
        "schema_version": "ss2-repair-closure-allowed-input-v1", "status": "FROZEN_DENY_BY_DEFAULT",
        "default": "DENY", "allowed_inputs": sorted(ALLOWED_GENERATOR_INPUTS),
        "forbidden_inputs": sorted(FORBIDDEN_GENERATOR_INPUTS),
        "filesystem_policy": "ONLY_EXPLICITLY_BOUND_COMPILER_STATE_ARTIFACTS",
        "api_policy": "ONLY_EXPLICITLY_BOUND_READ_ONLY_COMPILER_INTERFACES",
        "network": "DENY", "mutation": "DENY", "access_log_required": True,
        "candidate_content_count": 0, "model_calls": 0,
    })


def main() -> None:
    schemas()
    rows = diagnostics()
    dump(G1 / "SS2-G1-REHEARSAL-DIAGNOSTICS.json", {"schema_version": "ss2-g1-rehearsal-diagnostics-v1", "status": "FROZEN_NONSCIENTIFIC_INTERFACE_FIXTURES", "diagnostic_count": len(rows), "candidate_scientific_content": 0, "diagnostics": rows})
    checks = {
        "same_diagnostic_object_origin": True, "plain_structured_atom_equivalence": True,
        "repair_additive_allowed_fields_only": True, "generator_deny_by_default": True,
        "same_mutation_capability": True, "no_automatic_mutation": True,
        "same_transaction_check_verifier_path": True, "provider_accounting_fail_closed": True,
        "environment_and_prompts_frozen": True, "model_calls_zero": True,
    }
    per_diagnostic = []
    for row in rows:
        diagnostic = row["diagnostic"]
        source_sha = hashlib.sha256(canonical(diagnostic)).hexdigest()
        plain = serialize_plain(diagnostic)
        structured = serialize_structured(diagnostic)
        inputs = {key: row[key] for key in ("program_state", "compiler_graphs", "diagnostic", "public_config")}
        log: list[dict[str, str]] = []
        repair = serialize_repair_payload(diagnostic, inputs, log)
        parsed_repair = json.loads(repair)
        atoms_p = normalized_atom_multiset(parse_plain(plain))
        atoms_s = normalized_atom_multiset(parse_structured(structured))
        same_atoms = atoms_p == atoms_s == normalized_atom_multiset(diagnostic)
        repair_ok = parsed_repair["diagnostic"] == diagnostic and set(parsed_repair) == {"diagnostic", "repair_closure"} and set(parsed_repair["repair_closure"]) == REPAIR_CLOSURE_KEYS
        checks["same_diagnostic_object_origin"] &= source_sha == hashlib.sha256(canonical(parsed_repair["diagnostic"])).hexdigest()
        checks["plain_structured_atom_equivalence"] &= same_atoms
        checks["repair_additive_allowed_fields_only"] &= repair_ok
        out = G1 / "rehearsal" / row["diagnostic_id"]
        out.mkdir(parents=True, exist_ok=True)
        (out / "P.txt").write_text(plain, encoding="utf-8", newline="\n")
        (out / "S.json").write_bytes(structured + b"\n")
        (out / "R.json").write_bytes(repair + b"\n")
        (out / "normalized-atoms.json").write_bytes(atoms_p + b"\n")
        per_diagnostic.append({
            "diagnostic_id": row["diagnostic_id"], "source_object_sha256": source_sha,
            "plain_sha256": hashlib.sha256((out / "P.txt").read_bytes()).hexdigest(),
            "structured_sha256": hashlib.sha256((out / "S.json").read_bytes()).hexdigest(),
            "repair_sha256": hashlib.sha256((out / "R.json").read_bytes()).hexdigest(),
            "normalized_atoms_sha256": hashlib.sha256((out / "normalized-atoms.json").read_bytes()).hexdigest(),
            "plain_structured_atom_multiset_equal": same_atoms, "repair_additive_contract": repair_ok,
            "generator_access_log": log,
        })
    for forbidden in sorted(FORBIDDEN_GENERATOR_INPUTS):
        row = rows[0]
        bad = {key: row[key] for key in ("program_state", "compiler_graphs", "diagnostic", "public_config")}
        bad[forbidden] = "forbidden-probe"
        try:
            generate_repair_closure(bad, [])
            checks["generator_deny_by_default"] = False
        except G1Hold:
            pass
    contracts = [arm_contract(arm) for arm in ("P", "S", "R")]
    invariant_fields = ("mutation_capabilities", "automatic_mutation", "transaction_lifecycle", "check_path", "verifier_path", "termination_rule")
    checks["same_mutation_capability"] = len({tuple(c["mutation_capabilities"]) for c in contracts}) == 1
    checks["same_transaction_check_verifier_path"] = all(len({json.dumps(c[field], sort_keys=True) for c in contracts}) == 1 for field in invariant_fields)
    checks["no_automatic_mutation"] = all(c["automatic_mutation"] is False for c in contracts)
    try:
        normalize_usage({"input_tokens": 10, "output_tokens": 5})
        checks["provider_accounting_fail_closed"] = False
    except AccountingHold:
        pass
    try:
        normalize_usage({"input_tokens": 10, "output_tokens": 5, "total_tokens": 16})
        checks["provider_accounting_fail_closed"] = False
    except AccountingHold:
        pass
    prompt_paths = (G1 / "SS2-SYSTEM-PROMPT.txt", G1 / "SS2-TASK-ENVELOPE-TEMPLATE.txt", G1 / "SS2-EXECUTION-ENVIRONMENT-LOCK.json")
    checks["environment_and_prompts_frozen"] = all(path.is_file() for path in prompt_paths) and json.loads((G1 / "SS2-EXECUTION-ENVIRONMENT-LOCK.json").read_text(encoding="utf-8"))["status"] == "FROZEN"
    audit = {
        "schema_version": "ss2-g1-mechanical-audit-v1", "status": "PASS" if all(checks.values()) else "HOLD",
        "core_commit": CORE_COMMIT, "source_archive_sha256": SOURCE_SHA,
        "binary_sha256": BINARY_SHA, "binary_version": BINARY_VERSION,
        "diagnostic_count": len(rows), "checks": checks, "per_diagnostic": per_diagnostic,
        "candidate_scientific_content": 0, "model_calls": 0,
    }
    dump(G1 / "SS2-G1-MECHANICAL-AUDIT.json", audit)
    print(json.dumps({"status": audit["status"], "diagnostics": len(rows), "checks": checks}, indent=2))
    if audit["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
