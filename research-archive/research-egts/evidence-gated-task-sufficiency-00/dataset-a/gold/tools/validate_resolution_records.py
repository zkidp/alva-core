#!/usr/bin/env python3
"""Validate Dataset A third-adjudication resolution records."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


GOLD = Path(__file__).resolve().parents[1]
EXPECTED = {
    "instruction_sha256": "586914a75d69798a0fa8838ca2c1ef5b032c7e2894670b51f13f2b002f49be0b",
    "input_manifest_sha256": "72ae016a8b33865cfe0da1d332649361cc5fdb64fd036b321d55c49768c73aa3",
    "adjudicator_1_sha256": "4711cbf6cdc8ac9ce1aa0d160af6e60b9fe8d2f09c53945b7c4ef6bc7022ae77",
    "adjudicator_2_sha256": "87c53841153c4948451795f6864ee24cd26ff8f21f35548edbae0714e365db44",
    "comparison_sha256": "7efea4fceedda32dcddea16372911626e8c501ee06ec850c88f51c66961e9b73",
}
STATES = {"DETERMINATE_YES", "DETERMINATE_NO", "NOT_APPLICABLE", "UNRESOLVED"}
GATES = (
    "MISSING_TRIGGER",
    "MISSING_DOMAIN_BOUNDARY",
    "MISSING_STATE_SPACE",
    "MISSING_API_CONTRACT",
)
CLASS_NAMES = {
    "A": "NO_VALID_SEMANTIC_OBLIGATION",
    "B": "VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED",
    "C": "BOUNDARY_BLOCKED_QUALIFYING",
    "D": "UNRESOLVED",
}
SEMANTIC_FIELDS = (
    "candidate_obligations",
    "valid_obligation_ids",
    "gate_traces",
    "unresolved_outcome_changing_judgments",
    "class",
    "class_name",
    "decision_branch",
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def state(value: Any) -> str:
    return value if isinstance(value, str) else value.get("state", "")


def validate(path: Path) -> None:
    resolution = json.loads(path.read_text(encoding="utf-8"))
    inputs = json.loads((GOLD / "GOLD-INPUT-MANIFEST.json").read_text(encoding="utf-8"))["records"]
    first = json.loads((GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8"))["records"]
    second = json.loads((GOLD / "adjudicator-2" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8"))["records"]
    comparison = json.loads((GOLD / "PRE-RESOLUTION-COMPARISON.json").read_text(encoding="utf-8"))
    for key, expected in EXPECTED.items():
        require(resolution.get(key) == expected, f"top-level hash mismatch: {key}")
    require(resolution.get("schema_version") == 1, "schema version mismatch")
    require(resolution.get("model_experiment_outputs_consulted") == "NO", "model boundary violated")
    records = resolution.get("records")
    require(isinstance(records, list) and len(records) == 90, "resolution count must be 90")
    disagreements = {item["workload_id"]: item for item in comparison["disagreements"]}
    require(len(disagreements) == 90, "frozen disagreement count is not 90")
    counts: Counter[str] = Counter()
    dispositions: Counter[str] = Counter()
    for expected_input, adj1, adj2, item in zip(inputs, first, second, records):
        wid = expected_input["workload_id"]
        require(item.get("workload_id") == wid, f"workload order mismatch: {wid}")
        for key in ("candidate_id", "repository", "issue_number"):
            require(item.get(key) == expected_input[key], f"identity mismatch: {wid}/{key}")
        authority = expected_input["authoritative_evidence"]
        require(item.get("authoritative_title_sha256") == hashlib.sha256(authority["title"].encode("utf-8")).hexdigest(), f"title hash mismatch: {wid}")
        require(item.get("authoritative_body_sha256") == authority["body_sha256"], f"body hash mismatch: {wid}")
        require(item.get("supporting_material_consulted") == "NO", f"supporting boundary: {wid}")
        require(item.get("initial_adjudicator_1_class") == adj1["class"], f"adj1 class mismatch: {wid}")
        require(item.get("initial_adjudicator_2_class") == adj2["class"], f"adj2 class mismatch: {wid}")
        require(item.get("disagreement_dimensions") == disagreements[wid]["disagreement_dimensions"], f"dimensions mismatch: {wid}")
        disposition = item.get("resolution_disposition")
        require(disposition in {"ADOPT_ADJUDICATOR_1", "ADOPT_ADJUDICATOR_2", "THIRD_SYNTHESIS"}, f"invalid disposition: {wid}")
        require(isinstance(item.get("resolution_basis"), str) and item["resolution_basis"].strip(), f"missing resolution basis: {wid}")
        obligations = item.get("candidate_obligations")
        require(isinstance(obligations, list), f"obligations not list: {wid}")
        ids = [obligation.get("obligation_id") for obligation in obligations]
        require(len(ids) == len(set(ids)) and all(ids), f"obligation ids invalid: {wid}")
        require([obligation.get("evidence_order") for obligation in obligations] == sorted(obligation.get("evidence_order") for obligation in obligations), f"evidence order invalid: {wid}")
        for obligation in obligations:
            require(obligation.get("validity") in {"YES", "NO", "UNRESOLVED"}, f"validity invalid: {wid}")
            spans = obligation.get("evidence_spans")
            require(isinstance(spans, list) and spans, f"evidence spans missing: {wid}")
            for span in spans:
                require(span.get("source") in {"title", "body"}, f"span source invalid: {wid}")
                require(span.get("exact_text") in authority[span["source"]], f"span not verbatim: {wid}")
        valid_ids = [obligation["obligation_id"] for obligation in obligations if obligation["validity"] == "YES"]
        require(item.get("valid_obligation_ids") == valid_ids, f"valid ids mismatch: {wid}")
        traces = item.get("gate_traces")
        require([trace.get("obligation_id") for trace in traces] == valid_ids, f"gate trace ids mismatch: {wid}")
        gate_states = [state(trace[gate]) for trace in traces for gate in GATES]
        require(all(value in STATES for value in gate_states), f"gate state invalid: {wid}")
        unresolved_candidate = any(obligation["validity"] == "UNRESOLVED" for obligation in obligations)
        if any(value == "DETERMINATE_YES" for value in gate_states):
            expected_class = "C"
        elif valid_ids and all(value in {"DETERMINATE_NO", "NOT_APPLICABLE"} for value in gate_states):
            expected_class = "B"
        elif not valid_ids and not unresolved_candidate:
            expected_class = "A"
        else:
            expected_class = "D"
        require(item.get("class") == expected_class, f"total function mismatch: {wid}")
        require(item.get("class_name") == CLASS_NAMES[expected_class], f"class name mismatch: {wid}")
        if disposition == "ADOPT_ADJUDICATOR_1":
            require(all(item[field] == adj1[field] for field in SEMANTIC_FIELDS), f"adj1 adoption mismatch: {wid}")
        elif disposition == "ADOPT_ADJUDICATOR_2":
            require(all(item[field] == adj2[field] for field in SEMANTIC_FIELDS), f"adj2 adoption mismatch: {wid}")
        counts[expected_class] += 1
        dispositions[disposition] += 1
    print("resolution_validation=PASS")
    print(f"sha256={sha256_file(path)}")
    print("counts=" + ",".join(f"{key}:{counts[key]}" for key in "ABCD"))
    print("dispositions=" + ",".join(f"{key}:{dispositions[key]}" for key in sorted(dispositions)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    validate(args.record.resolve())


if __name__ == "__main__":
    main()
