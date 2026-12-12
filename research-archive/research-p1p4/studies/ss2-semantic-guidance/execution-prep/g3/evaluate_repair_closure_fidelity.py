#!/usr/bin/env python3
"""Deterministic post-construction SS2 repair-closure fidelity evaluator."""

import argparse
import hashlib
import json
from pathlib import Path

ALLOWED = {"compiler_graphs", "diagnostic", "program_state", "public_config"}


def raw_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def site_key(site: dict) -> str:
    return f"{site['entity']}@{site['location']}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-id", required=True)
    parser.add_argument("--mechanical-impact-oracle", type=Path, required=True)
    parser.add_argument("--repair-closure", type=Path, required=True)
    parser.add_argument("--compiler-evidence-registry", type=Path, required=True)
    parser.add_argument("--generator-access-log", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    mio, closure = load(args.mechanical_impact_oracle), load(args.repair_closure)
    evidence, accesses = load(args.compiler_evidence_registry), load(args.generator_access_log)
    m = {site_key(site) for site in mio["sites"]}
    c = {site_key(site) for site in closure["affected_sites"]}
    intersection = m & c
    recall = len(intersection) / len(m) if m else 0.0
    precision = len(intersection) / len(c) if c else 0.0
    false_positives = len(c - m)
    evidence_by_site = evidence["sites"]
    evidence_valid = all(
        key in evidence_by_site and evidence_by_site[key] == site.get("evidence")
        for site in closure["affected_sites"] for key in [site_key(site)]
    )
    forbidden_access_count = sum(
        1 for entry in accesses["accesses"]
        if entry.get("input") not in ALLOWED or entry.get("decision") != "ALLOW"
    )
    checks = {
        "mechanical_impact_nonempty": bool(m), "recall_exactly_one": recall == 1.0,
        "precision_at_least_0_75": precision >= 0.75, "false_positives_at_most_two": false_positives <= 2,
        "all_emitted_sites_have_valid_compiler_evidence": evidence_valid,
        "forbidden_generator_access_zero": forbidden_access_count == 0,
    }
    passed = all(checks.values())
    record = {
        "schema_version": "ss2-repair-closure-fidelity-record-v1", "candidate_id": args.candidate_id,
        "mechanical_impact_oracle_sha256": raw_sha(args.mechanical_impact_oracle), "repair_closure_sha256": raw_sha(args.repair_closure),
        "metrics": {"recall": recall, "precision": precision, "false_positive_count": false_positives, "compiler_evidence_validity": evidence_valid, "forbidden_access_count": forbidden_access_count},
        "checks": checks, "disposition": "PASS" if passed else "HOLD_SS2_REPAIR_CLOSURE_TREATMENT_FIDELITY",
    }
    args.output.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
