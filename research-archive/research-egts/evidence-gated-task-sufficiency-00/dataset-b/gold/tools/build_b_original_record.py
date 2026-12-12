#!/usr/bin/env python3
"""Assemble one independent B-original adjudication record from decision lines.

Usage: build_b_original_record.py <adjudicator_id> <decisions_glob...>
Writes gold/<adjudicator_id>/INITIAL-ADJUDICATION.json after validating
identity, verbatim evidence spans, obligation/gate alignment, and the frozen
A/B/C/D total function.
"""

from __future__ import annotations

import glob
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


GOLD = Path(__file__).resolve().parents[1]
MANIFEST = GOLD / "B-ORIGINAL-INPUT-MANIFEST.json"
INSTRUCTION_SHA256 = "de02d282e563979edb60bc2b37ad5388b22eb6c078a7b173acac916d430df83a"
INPUT_SHA256 = "b80054ffa74eabf706b9e9c3d0d3e1c83663f16b814f1fb250e0baac830830bf"
STATES = {"DETERMINATE_YES", "DETERMINATE_NO", "NOT_APPLICABLE", "UNRESOLVED"}
GATES = (
    "MISSING_TRIGGER",
    "MISSING_DOMAIN_BOUNDARY",
    "MISSING_STATE_SPACE",
    "MISSING_API_CONTRACT",
)
GATE_KEY_MAP = {
    "TRIGGER": "MISSING_TRIGGER",
    "DOMAIN_BOUNDARY": "MISSING_DOMAIN_BOUNDARY",
    "STATE_SPACE": "MISSING_STATE_SPACE",
    "API_CONTRACT": "MISSING_API_CONTRACT",
}
CLASS_NAMES = {
    "A": "NO_VALID_SEMANTIC_OBLIGATION",
    "B": "VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED",
    "C": "BOUNDARY_BLOCKED_QUALIFYING",
    "D": "UNRESOLVED",
}
BRANCHES = {"A": "2", "B": "5", "C": "4", "D": "1"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    adjudicator = sys.argv[1]
    decision_paths: list[Path] = []
    for pattern in sys.argv[2:]:
        decision_paths.extend(sorted(Path(p) for p in glob.glob(str(pattern))))
    require(decision_paths, "no decision files")

    decisions: dict[str, dict[str, Any]] = {}
    for path in decision_paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            decisions[entry["wid"]] = entry

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inputs = manifest["records"]
    require(len(inputs) == 186, "manifest must have 186 records")
    require(len(decisions) == 186, f"decisions must cover 186, got {len(decisions)}")

    records: list[dict[str, Any]] = []
    for expected in inputs:
        wid = expected["workload_id"]
        decision = decisions.get(wid)
        require(decision is not None, f"missing decision for {wid}")
        authority = expected["authoritative_evidence"]
        title_sha256 = hashlib.sha256(authority["title"].encode("utf-8")).hexdigest()

        obligations: list[dict[str, Any]] = []
        for obligation in decision.get("obligations", []):
            spans = []
            for span in obligation["spans"]:
                source = span["source"]
                text = span["text"]
                require(source in {"title", "body"}, f"{wid}: bad span source")
                if text not in authority[source] and "\n" in text:
                    crlf_text = text.replace("\n", "\r\n")
                    if crlf_text in authority[source]:
                        text = crlf_text
                require(text in authority[source], f"{wid}: non-verbatim span: {text[:80]!r}")
                spans.append({"source": source, "exact_text": text})
            obligations.append(
                {
                    "obligation_id": obligation["id"],
                    "evidence_order": obligation["order"],
                    "evidence_spans": spans,
                    "proposition": obligation["prop"],
                    "modality": obligation["modality"],
                    "validity": obligation["validity"],
                    "validity_rule_trace": obligation["rules"],
                    "alternative_solution_note": obligation.get("alt", ""),
                }
            )

        valid_ids = [
            obligation["obligation_id"]
            for obligation in obligations
            if obligation["validity"] == "YES"
        ]
        gate_traces: list[dict[str, Any]] = []
        gate_states: list[str] = []
        for valid_id in valid_ids:
            gates = decision.get("gates", {}).get(valid_id, {})
            trace: dict[str, Any] = {"obligation_id": valid_id}
            for gate in GATES:
                short = next((k for k, v in GATE_KEY_MAP.items() if v == gate), gate)
                value = gates.get(short)
                require(
                    isinstance(value, dict) and value.get("state") in STATES,
                    f"{wid}/{valid_id}: invalid gate {gate}",
                )
                trace[gate] = {"state": value["state"], "rationale": value.get("rationale", "")}
                gate_states.append(value["state"])
            gate_traces.append(trace)

        unresolved_candidate = any(
            obligation["validity"] == "UNRESOLVED" for obligation in obligations
        )
        if any(value == "DETERMINATE_YES" for value in gate_states):
            expected_class = "C"
        elif valid_ids and all(
            value in {"DETERMINATE_NO", "NOT_APPLICABLE"} for value in gate_states
        ):
            expected_class = "B"
        elif not valid_ids and not unresolved_candidate:
            expected_class = "A"
        else:
            expected_class = "D"
        require(
            decision["class"] == expected_class,
            f"{wid}: class mismatch decision={decision['class']} function={expected_class}",
        )

        records.append(
            {
                "workload_id": wid,
                "candidate_id": expected["candidate_id"],
                "repository": expected["repository"],
                "issue_number": expected["issue_number"],
                "authoritative_title_sha256": title_sha256,
                "authoritative_body_sha256": authority["body_sha256"],
                "candidate_obligations": obligations,
                "valid_obligation_ids": valid_ids,
                "valid_obligation_count": len(valid_ids),
                "gate_traces": gate_traces,
                "unresolved_outcome_changing_judgments": decision.get("unresolved", []),
                "class": expected_class,
                "class_name": CLASS_NAMES[expected_class],
                "decision_branch": BRANCHES[expected_class],
                "supporting_material_consulted": "NO",
                "adjudication_note": decision.get("note", ""),
            }
        )

    record = {
        "schema_version": 1,
        "adjudicator_id": adjudicator,
        "instruction_sha256": INSTRUCTION_SHA256,
        "input_manifest_sha256": INPUT_SHA256,
        "independence_attestation": True,
        "model_experiment_outputs_consulted": "NO",
        "records": records,
    }
    output = GOLD / adjudicator / "INITIAL-ADJUDICATION.json"
    write_json(output, record)
    print(f"records={len(records)}")
    print(f"sha256={hashlib.sha256(output.read_bytes()).hexdigest()}")
    counts = {key: 0 for key in "ABCD"}
    for item in records:
        counts[item["class"]] += 1
    print("counts=" + ",".join(f"{key}:{counts[key]}" for key in "ABCD"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
