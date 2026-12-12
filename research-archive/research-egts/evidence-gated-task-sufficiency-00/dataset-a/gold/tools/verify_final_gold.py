#!/usr/bin/env python3
"""Offline consistency verifier for frozen Dataset A final gold artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


GOLD = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gold-dir", type=Path, default=GOLD)
    args = parser.parse_args()
    gold = args.gold_dir.resolve()
    final = gold / "final"
    inputs = json.loads((gold / "GOLD-INPUT-MANIFEST.json").read_text(encoding="utf-8"))["records"]
    resolution_path = gold / "resolver" / "RESOLUTION-RECORDS.json"
    resolution = json.loads(resolution_path.read_text(encoding="utf-8"))
    manifest_path = final / "FINAL-GOLD-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    aggregate = json.loads((final / "GOLD-AGGREGATE.json").read_text(encoding="utf-8"))
    audit = json.loads((final / "GOLD-AUDIT.json").read_text(encoding="utf-8"))
    hash_path = final / "FINAL-GOLD-HASHES.sha256"
    hash_lines = [line.split("  ", 1) for line in hash_path.read_text(encoding="utf-8").splitlines() if line]
    require(len(inputs) == len(resolution["records"]) == len(manifest["records"]) == len(hash_lines) == 90, "record cardinality mismatch")
    require(manifest["resolution_records_sha256"] == sha256(resolution_path), "resolution hash mismatch")
    require(sha256(gold / "adjudicator-1" / "INITIAL-ADJUDICATION.json") == resolution["adjudicator_1_sha256"], "adjudicator 1 hash mismatch")
    require(sha256(gold / "adjudicator-2" / "INITIAL-ADJUDICATION.json") == resolution["adjudicator_2_sha256"], "adjudicator 2 hash mismatch")
    require(manifest["final_gold_hashes_sha256"] == sha256(hash_path), "hash-manifest hash mismatch")
    classes: Counter[str] = Counter()
    domains: dict[str, Counter[str]] = defaultdict(Counter)
    valid_count = 0
    for source, resolved, indexed, (expected_hash, relative) in zip(inputs, resolution["records"], manifest["records"], hash_lines):
        wid = source["workload_id"]
        require(resolved["workload_id"] == indexed["workload_id"] == wid, f"order mismatch: {wid}")
        require(relative == f"workloads/{wid}.json", f"hash path mismatch: {wid}")
        record_path = final / relative
        require(sha256(record_path) == expected_hash == indexed["record_sha256"], f"record hash mismatch: {wid}")
        record = json.loads(record_path.read_text(encoding="utf-8"))
        require(record["class"] == resolved["class"] == indexed["class"], f"class mismatch: {wid}")
        require(record["candidate_obligations"] == resolved["candidate_obligations"], f"obligation mismatch: {wid}")
        require(record["gate_traces"] == resolved["gate_traces"], f"gate mismatch: {wid}")
        require(record["model_experiment_outputs_consulted"] == "NO", f"model boundary mismatch: {wid}")
        classes[record["class"]] += 1
        domains[source["domain"]][record["class"]] += 1
        valid_count += len(record["valid_obligation_ids"])
    expected_counts = {key: classes[key] for key in "ABCD"}
    require(manifest["class_counts"] == aggregate["class_counts"] == expected_counts, "aggregate class mismatch")
    require(manifest["valid_obligation_count"] == aggregate["valid_obligation_count"] == valid_count, "valid obligation mismatch")
    require(all(sum(counts.values()) == 10 for counts in domains.values()) and len(domains) == 9, "domain quota mismatch")
    require(all(value is True for value in audit["checks"].values()), "audit contains failed check")
    require(audit["resolution_records_sha256"] == sha256(resolution_path), "audit resolution hash mismatch")
    require(audit["final_gold_manifest_sha256"] == sha256(manifest_path), "audit manifest hash mismatch")
    require(audit["final_gold_hashes_sha256"] == sha256(hash_path), "audit hash-manifest mismatch")
    print("final_gold_verification=PASS")
    print("records=90")
    print("counts=" + ",".join(f"{key}:{classes[key]}" for key in "ABCD"))
    print(f"valid_obligations={valid_count}")


if __name__ == "__main__":
    main()
