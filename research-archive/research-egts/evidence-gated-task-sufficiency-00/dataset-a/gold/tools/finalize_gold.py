#!/usr/bin/env python3
"""Generate final Dataset A per-workload gold, aggregate, and audit records."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


GOLD = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as tmp:
        tmp.write(payload)
        temporary = Path(tmp.name)
    temporary.replace(path)


def write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value.rstrip() + "\n", encoding="utf-8", newline="\n")


def finalize(resolution_path: Path) -> None:
    resolution = json.loads(resolution_path.read_text(encoding="utf-8"))
    comparison = json.loads((GOLD / "PRE-RESOLUTION-COMPARISON.json").read_text(encoding="utf-8"))
    inputs = json.loads((GOLD / "GOLD-INPUT-MANIFEST.json").read_text(encoding="utf-8"))["records"]
    if len(resolution["records"]) != 90:
        raise RuntimeError("resolution count is not 90")
    input_by_id = {item["workload_id"]: item for item in inputs}
    final_dir = GOLD / "final" / "workloads"
    final_records = []
    hash_lines = []
    class_counts: Counter[str] = Counter()
    disposition_counts: Counter[str] = Counter()
    domain_counts: dict[str, Counter[str]] = defaultdict(Counter)
    valid_obligation_count = 0
    for item in resolution["records"]:
        wid = item["workload_id"]
        source = input_by_id[wid]
        final_record = {
            "schema_version": 1,
            "gold_status": "RESOLVED_CONSENSUS",
            "workload_id": wid,
            "candidate_id": item["candidate_id"],
            "domain": source["domain"],
            "repository_id": source["repository_id"],
            "repository": item["repository"],
            "issue_number": item["issue_number"],
            "bundle_manifest_sha256": source["bundle_manifest_sha256"],
            "authoritative_title_sha256": item["authoritative_title_sha256"],
            "authoritative_body_sha256": item["authoritative_body_sha256"],
            "candidate_obligations": item["candidate_obligations"],
            "valid_obligation_ids": item["valid_obligation_ids"],
            "gate_traces": item["gate_traces"],
            "unresolved_outcome_changing_judgments": item[
                "unresolved_outcome_changing_judgments"
            ],
            "class": item["class"],
            "class_name": item["class_name"],
            "decision_branch": item["decision_branch"],
            "supporting_material_consulted": item["supporting_material_consulted"],
            "adjudication_note": item["adjudication_note"],
            "resolution": {
                "initial_adjudicator_1_class": item["initial_adjudicator_1_class"],
                "initial_adjudicator_2_class": item["initial_adjudicator_2_class"],
                "disagreement_dimensions": item["disagreement_dimensions"],
                "resolution_disposition": item["resolution_disposition"],
                "resolution_basis": item["resolution_basis"],
            },
            "model_experiment_outputs_consulted": "NO",
        }
        path = final_dir / f"{wid}.json"
        write_json(path, final_record)
        digest = sha256_file(path)
        hash_lines.append(f"{digest}  workloads/{wid}.json")
        final_records.append(
            {
                "workload_id": wid,
                "candidate_id": item["candidate_id"],
                "repository": item["repository"],
                "issue_number": item["issue_number"],
                "domain": source["domain"],
                "class": item["class"],
                "class_name": item["class_name"],
                "valid_obligation_count": len(item["valid_obligation_ids"]),
                "resolution_disposition": item["resolution_disposition"],
                "record_sha256": digest,
            }
        )
        class_counts[item["class"]] += 1
        disposition_counts[item["resolution_disposition"]] += 1
        domain_counts[source["domain"]][item["class"]] += 1
        valid_obligation_count += len(item["valid_obligation_ids"])
    hashes_path = GOLD / "final" / "FINAL-GOLD-HASHES.sha256"
    write_text(hashes_path, "\n".join(hash_lines))
    manifest = {
        "schema_version": 1,
        "status": "DATASET_A_FINAL_GOLD_RESOLVED",
        "resolution_records_sha256": sha256_file(resolution_path),
        "workload_count": 90,
        "class_counts": {key: class_counts[key] for key in "ABCD"},
        "valid_obligation_count": valid_obligation_count,
        "records": final_records,
        "final_gold_hashes_sha256": sha256_file(hashes_path),
        "model_experiment_outputs_consulted": "NO",
    }
    write_json(GOLD / "final" / "FINAL-GOLD-MANIFEST.json", manifest)
    aggregate = {
        "schema_version": 1,
        "n": 90,
        "class_counts": {key: class_counts[key] for key in "ABCD"},
        "class_fractions": {key: class_counts[key] / 90 for key in "ABCD"},
        "per_domain_counts": {
            domain: {key: counts[key] for key in "ABCD"}
            for domain, counts in sorted(domain_counts.items())
        },
        "valid_obligation_count": valid_obligation_count,
        "pre_resolution_exact_class_agreement": comparison["exact_class_agreement"],
        "pre_resolution_exact_class_agreement_count": comparison[
            "exact_class_agreement_count"
        ],
        "pre_resolution_cohens_kappa": comparison["cohens_kappa"],
        "resolution_disposition_counts": dict(sorted(disposition_counts.items())),
    }
    write_json(GOLD / "final" / "GOLD-AGGREGATE.json", aggregate)
    aggregate_lines = [
        "# Dataset A Gold Aggregate",
        "",
        "```text",
        "n : 90",
        *[
            f"{key} : {class_counts[key]}/90 ({class_counts[key] / 90:.6f})"
            for key in "ABCD"
        ],
        f"valid obligations : {valid_obligation_count}",
        f"pre-resolution exact class agreement : {comparison['exact_class_agreement_count']}/90 ({comparison['exact_class_agreement']:.6f})",
        f"pre-resolution Cohen's kappa : {comparison['cohens_kappa']:.6f}",
        "```",
        "",
        "| domain | A | B | C | D | total |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for domain, counts in sorted(domain_counts.items()):
        aggregate_lines.append(
            f"| {domain} | {counts['A']} | {counts['B']} | {counts['C']} | {counts['D']} | {sum(counts.values())} |"
        )
    write_text(GOLD / "final" / "GOLD-AGGREGATE.md", "\n".join(aggregate_lines))
    checks = {
        "90_final_per_workload_records": len(final_records) == 90,
        "exactly_one_class_per_workload": sum(class_counts.values()) == 90,
        "all_disagreements_resolved": len(resolution["records"]) == comparison["disagreement_count"],
        "initial_records_preserved": (
            sha256_file(GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json")
            == resolution["adjudicator_1_sha256"]
            and sha256_file(GOLD / "adjudicator-2" / "INITIAL-ADJUDICATION.json")
            == resolution["adjudicator_2_sha256"]
        ),
        "title_body_authority_only": all(
            item["supporting_material_consulted"] == "NO"
            for item in resolution["records"]
        ),
        "no_model_experiment_outputs_consulted": (
            resolution["model_experiment_outputs_consulted"] == "NO"
        ),
        "final_hash_manifest_complete": len(hash_lines) == 90,
    }
    audit = {
        "schema_version": 1,
        "status": "DATASET_A_GOLD_AUDIT_PASS",
        "checks": checks,
        "input_manifest_sha256": resolution["input_manifest_sha256"],
        "adjudicator_1_sha256": resolution["adjudicator_1_sha256"],
        "adjudicator_2_sha256": resolution["adjudicator_2_sha256"],
        "comparison_sha256": resolution["comparison_sha256"],
        "resolution_records_sha256": sha256_file(resolution_path),
        "final_gold_manifest_sha256": sha256_file(
            GOLD / "final" / "FINAL-GOLD-MANIFEST.json"
        ),
        "final_gold_hashes_sha256": sha256_file(hashes_path),
    }
    if not all(value is True for value in checks.values()):
        raise RuntimeError("gold audit check failed")
    write_json(GOLD / "final" / "GOLD-AUDIT.json", audit)
    audit_lines = [
        "# Dataset A Gold Audit",
        "",
        "| check | result |",
        "|---|---|",
    ]
    for name, result in checks.items():
        display = "PASS" if result is True else "FAIL"
        audit_lines.append(f"| {name} | {display} |")
    write_text(GOLD / "final" / "GOLD-AUDIT.md", "\n".join(audit_lines))
    print("gold_finalization=PASS")
    print("counts=" + ",".join(f"{key}:{class_counts[key]}" for key in "ABCD"))
    print(f"valid_obligations={valid_obligation_count}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("resolution_records", type=Path)
    args = parser.parse_args()
    finalize(args.resolution_records.resolve())


if __name__ == "__main__":
    main()
