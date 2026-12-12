#!/usr/bin/env python3
"""Compare two frozen independent Dataset B B-original initial adjudications."""

from __future__ import annotations

import argparse
import json
import math
import re
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


GOLD = Path(__file__).resolve().parents[1]
CLASSES = "ABCD"
GATES = (
    "MISSING_TRIGGER",
    "MISSING_DOMAIN_BOUNDARY",
    "MISSING_STATE_SPACE",
    "MISSING_API_CONTRACT",
)


def normalize(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value).strip().lower())


def state(value: Any) -> str:
    return value if isinstance(value, str) else value.get("state", "")


def obligation_signature(record: dict[str, Any]) -> list[dict[str, Any]]:
    signatures = []
    for obligation in record["candidate_obligations"]:
        signatures.append(
            {
                "evidence_order": obligation["evidence_order"],
                "evidence_spans": [
                    (span["source"], normalize(span["exact_text"]))
                    for span in obligation["evidence_spans"]
                ],
                "modality": normalize(obligation["modality"]),
                "validity": obligation["validity"],
                "alternative_solution_note": normalize(
                    obligation.get("alternative_solution_note")
                ),
            }
        )
    return signatures


def gate_signature(record: dict[str, Any]) -> list[tuple[str, ...]]:
    return [tuple(state(trace[gate]) for gate in GATES) for trace in record["gate_traces"]]


def unresolved_signature(record: dict[str, Any]) -> list[str]:
    return sorted(normalize(value) for value in record["unresolved_outcome_changing_judgments"])


def write_json(path: Path, value: Any) -> None:
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode(
        "utf-8"
    )
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as tmp:
        tmp.write(payload)
        temporary = Path(tmp.name)
    temporary.replace(path)


def write_text(path: Path, value: str) -> None:
    path.write_text(value.rstrip() + "\n", encoding="utf-8", newline="\n")


def compare(path1: Path, path2: Path) -> None:
    first = json.loads(path1.read_text(encoding="utf-8"))
    second = json.loads(path2.read_text(encoding="utf-8"))
    records1 = first["records"]
    records2 = second["records"]
    if len(records1) != 186 or len(records2) != 186:
        raise RuntimeError("both records must contain 186 workloads")
    matrix = {left: {right: 0 for right in CLASSES} for left in CLASSES}
    disagreements: list[dict[str, Any]] = []
    exact_classes = 0
    detailed_agreements = 0
    for left, right in zip(records1, records2):
        if left["workload_id"] != right["workload_id"]:
            raise RuntimeError("workload order mismatch")
        matrix[left["class"]][right["class"]] += 1
        dimensions = []
        if left["class"] == right["class"]:
            exact_classes += 1
        else:
            dimensions.append("class")
        if obligation_signature(left) != obligation_signature(right):
            dimensions.append("candidate_obligations")
        if gate_signature(left) != gate_signature(right):
            dimensions.append("gate_states")
        if unresolved_signature(left) != unresolved_signature(right):
            dimensions.append("unresolved_outcome_changing_judgments")
        if dimensions:
            disagreements.append(
                {
                    "workload_id": left["workload_id"],
                    "candidate_id": left["candidate_id"],
                    "repository": left["repository"],
                    "issue_number": left["issue_number"],
                    "adjudicator_1_class": left["class"],
                    "adjudicator_2_class": right["class"],
                    "disagreement_dimensions": dimensions,
                }
            )
        else:
            detailed_agreements += 1
    n = 186
    observed = exact_classes / n
    left_counts = Counter(item["class"] for item in records1)
    right_counts = Counter(item["class"] for item in records2)
    expected = sum(left_counts[key] * right_counts[key] for key in CLASSES) / (n * n)
    kappa = None if math.isclose(expected, 1.0) else (observed - expected) / (1.0 - expected)
    output = {
        "schema_version": 1,
        "status": "PRE_RESOLUTION_COMPARISON_COMPLETE",
        "n": n,
        "adjudicator_1_counts": {key: left_counts[key] for key in CLASSES},
        "adjudicator_2_counts": {key: right_counts[key] for key in CLASSES},
        "class_confusion_matrix_rows_adjudicator_1_columns_adjudicator_2": matrix,
        "exact_class_agreement_count": exact_classes,
        "exact_class_agreement": observed,
        "cohens_kappa": kappa,
        "detailed_agreement_count": detailed_agreements,
        "disagreement_count": len(disagreements),
        "disagreements": disagreements,
        "initial_records_modified": False,
    }
    write_json(GOLD / "PRE-RESOLUTION-COMPARISON.json", output)
    lines = [
        "# Dataset B Pre-Resolution Agreement / Disagreement",
        "",
        "```text",
        f"n                         : {n}",
        f"exact class agreement     : {exact_classes}/{n} ({observed:.6f})",
        f"Cohen's kappa              : {'UNDEFINED' if kappa is None else f'{kappa:.6f}'}",
        f"detailed agreement         : {detailed_agreements}/{n}",
        f"requires third resolution  : {len(disagreements)}",
        "initial records modified  : NO",
        "```",
        "",
        "| workload | issue | adj-1 | adj-2 | disagreement dimensions |",
        "|---|---|---|---|---|",
    ]
    for item in disagreements:
        lines.append(
            f"| {item['workload_id']} | `{item['repository']}#{item['issue_number']}` | {item['adjudicator_1_class']} | {item['adjudicator_2_class']} | {', '.join(item['disagreement_dimensions'])} |"
        )
    write_text(GOLD / "PRE-RESOLUTION-COMPARISON.md", "\n".join(lines))
    print("comparison=PASS")
    print(f"exact_class_agreement={exact_classes}/186")
    print(f"cohens_kappa={kappa}")
    print(f"disagreements={len(disagreements)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("adjudicator_1", type=Path)
    parser.add_argument("adjudicator_2", type=Path)
    args = parser.parse_args()
    compare(args.adjudicator_1.resolve(), args.adjudicator_2.resolve())


if __name__ == "__main__":
    main()
