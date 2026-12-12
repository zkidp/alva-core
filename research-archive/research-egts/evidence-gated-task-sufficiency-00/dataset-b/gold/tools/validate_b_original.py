#!/usr/bin/env python3
"""Validate one independent Dataset B B-original initial adjudication record."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


GOLD = Path(__file__).resolve().parents[1]
INPUT = GOLD / "B-ORIGINAL-INPUT-MANIFEST.json"
INSTRUCTION_SHA256 = "de02d282e563979edb60bc2b37ad5388b22eb6c078a7b173acac916d430df83a"
INPUT_SHA256 = "b80054ffa74eabf706b9e9c3d0d3e1c83663f16b814f1fb250e0baac830830bf"
STATES = {"DETERMINATE_YES", "DETERMINATE_NO", "NOT_APPLICABLE", "UNRESOLVED"}
GATES = {
    "MISSING_TRIGGER",
    "MISSING_DOMAIN_BOUNDARY",
    "MISSING_STATE_SPACE",
    "MISSING_API_CONTRACT",
}
CLASS_NAMES = {
    "A": "NO_VALID_SEMANTIC_OBLIGATION",
    "B": "VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED",
    "C": "BOUNDARY_BLOCKED_QUALIFYING",
    "D": "UNRESOLVED",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def state(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get("state", "")
    return ""


def validate(path: Path) -> Counter[str]:
    inputs = json.loads(INPUT.read_text(encoding="utf-8"))["records"]
    record = json.loads(path.read_text(encoding="utf-8"))
    require(record.get("schema_version") == 1, "schema_version must be 1")
    require(record.get("instruction_sha256") == INSTRUCTION_SHA256, "instruction hash mismatch")
    require(record.get("input_manifest_sha256") == INPUT_SHA256, "input hash mismatch")
    require(record.get("independence_attestation") is True, "independence attestation missing")
    require(record.get("model_experiment_outputs_consulted") == "NO", "model output boundary violated")
    records = record.get("records")
    require(isinstance(records, list) and len(records) == 186, "record count must be 186")
    counts: Counter[str] = Counter()
    for expected, item in zip(inputs, records):
        wid = expected["workload_id"]
        require(item.get("workload_id") == wid, f"workload order mismatch: {wid}")
        for key in ("candidate_id", "repository", "issue_number"):
            require(item.get(key) == expected[key], f"identity mismatch {wid}/{key}")
        authority = expected["authoritative_evidence"]
        title_sha256 = hashlib.sha256(authority["title"].encode("utf-8")).hexdigest()
        require(item.get("authoritative_title_sha256") == title_sha256, f"title hash mismatch: {wid}")
        require(item.get("authoritative_body_sha256") == authority["body_sha256"], f"body hash mismatch: {wid}")
        require(item.get("supporting_material_consulted") == "NO", f"supporting material boundary: {wid}")
        obligations = item.get("candidate_obligations")
        require(isinstance(obligations, list), f"candidate obligations not list: {wid}")
        ids = [obligation.get("obligation_id") for obligation in obligations]
        require(all(isinstance(value, str) and value for value in ids), f"invalid obligation id: {wid}")
        require(len(ids) == len(set(ids)), f"duplicate obligation id: {wid}")
        orders = [obligation.get("evidence_order") for obligation in obligations]
        require(orders == sorted(orders), f"obligation evidence order not sorted: {wid}")
        for obligation in obligations:
            require(obligation.get("validity") in {"YES", "NO", "UNRESOLVED"}, f"invalid validity: {wid}")
            spans = obligation.get("evidence_spans")
            require(isinstance(spans, list) and spans, f"missing evidence span: {wid}/{obligation['obligation_id']}")
            for span in spans:
                source = span.get("source")
                exact = span.get("exact_text")
                require(source in {"title", "body"}, f"invalid span source: {wid}")
                require(isinstance(exact, str) and exact, f"empty evidence span: {wid}")
                require(exact in authority[source], f"non-verbatim evidence span: {wid}")
            require(isinstance(obligation.get("validity_rule_trace"), list), f"missing rule trace: {wid}")
        valid_ids = item.get("valid_obligation_ids")
        require(isinstance(valid_ids, list), f"valid obligation ids not list: {wid}")
        expected_valid = [obligation["obligation_id"] for obligation in obligations if obligation["validity"] == "YES"]
        require(valid_ids == expected_valid, f"valid obligation list mismatch: {wid}")
        traces = item.get("gate_traces")
        require(isinstance(traces, list), f"gate traces not list: {wid}")
        require([trace.get("obligation_id") for trace in traces] == valid_ids, f"gate trace ids mismatch: {wid}")
        gate_states: list[str] = []
        for trace in traces:
            for gate in GATES:
                current = state(trace.get(gate))
                require(current in STATES, f"invalid gate state: {wid}/{gate}")
                if isinstance(trace.get(gate), dict):
                    require(isinstance(trace[gate].get("rationale"), str), f"missing gate rationale: {wid}/{gate}")
                gate_states.append(current)
        unresolved_candidate = any(obligation["validity"] == "UNRESOLVED" for obligation in obligations)
        if any(value == "DETERMINATE_YES" for value in gate_states):
            expected_class = "C"
        elif valid_ids and all(value in {"DETERMINATE_NO", "NOT_APPLICABLE"} for value in gate_states):
            expected_class = "B"
        elif not valid_ids and not unresolved_candidate:
            expected_class = "A"
        else:
            expected_class = "D"
        require(item.get("class") == expected_class, f"total-function class mismatch: {wid}")
        require(item.get("class_name") == CLASS_NAMES[expected_class], f"class name mismatch: {wid}")
        require(isinstance(item.get("decision_branch"), str) and item["decision_branch"], f"missing branch: {wid}")
        require(isinstance(item.get("unresolved_outcome_changing_judgments"), list), f"unresolved list missing: {wid}")
        require(isinstance(item.get("adjudication_note"), str), f"adjudication note missing: {wid}")
        counts[expected_class] += 1
    require(sum(counts.values()) == 186, "class denominator mismatch")
    print("validation=PASS")
    print(f"adjudicator_id={record['adjudicator_id']}")
    print(f"sha256={sha256_file(path)}")
    print("counts=" + ",".join(f"{key}:{counts[key]}" for key in "ABCD"))
    return counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    validate(args.record.resolve())


if __name__ == "__main__":
    main()
