#!/usr/bin/env python3
"""Verify condition-blind UNC/LCR adjudication inputs and their frozen pins."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.study_root.resolve()
    directory = root / "model-results" / "final-20260826" / "normative-adjudication"
    manifest = json.loads((directory / "INPUT-MANIFEST.json").read_text(encoding="utf-8"))
    authority = json.loads((directory / "WORKLOAD-AUTHORITY.json").read_text(encoding="utf-8"))["records"]
    unc = json.loads((directory / "UNC-UNITS.json").read_text(encoding="utf-8"))["units"]
    lcr = json.loads((directory / "LCR-UNITS.json").read_text(encoding="utf-8"))["units"]
    observations = [json.loads(line) for line in (directory / "OBSERVATIONS.jsonl").read_text(encoding="utf-8").splitlines() if line]
    occurrences = [json.loads(line) for line in (directory / "OCCURRENCES.jsonl").read_text(encoding="utf-8").splitlines() if line]
    for name, expected in manifest["artifacts"].items():
        require(sha256(directory / name) == expected, f"artifact hash mismatch: {name}")
    require(len(authority) == 90 and [item["workload_id"] for item in authority] == [f"W{i:03d}" for i in range(1, 91)], "authority order mismatch")
    require(len(unc) == 6328 and len(lcr) == 12671, "unit cardinality mismatch")
    require(len(observations) == 3240 and len(occurrences) == 7223, "observation/occurrence count mismatch")
    require(len({(item["workload_id"], item["commitment_sha256"]) for item in unc}) == len(unc), "UNC deduplication mismatch")
    require(len({(item["workload_id"], item["gold_obligation_id"], item["commitment_sha256"]) for item in lcr}) == len(lcr), "LCR deduplication mismatch")
    allowed_blind_keys = {"unit_id", "workload_id", "commitment_sha256", "exact_commitment_text", "gold_obligation_id", "gold_proposition", "gold_modality"}
    require(all(set(item) <= allowed_blind_keys for item in unc + lcr), "blind unit contains forbidden key")
    authority_by_id = {item["workload_id"]: item for item in authority}
    require(all(authority_by_id[item["workload_id"]]["gold_class"] == "B" for item in lcr), "LCR contains non-B workload")
    valid_pairs = {(item["workload_id"], obligation["obligation_id"]) for item in authority for obligation in item["valid_gold_obligations"]}
    require(all((item["workload_id"], item["gold_obligation_id"]) in valid_pairs for item in lcr), "LCR obligation identity mismatch")
    require(sum(item["commitment_output_unknown"] for item in observations) == 102, "unknown commitment-output count mismatch")
    require(sum(item["commitment_output_unknown"] and item["condition"] == 1 for item in observations) == 1, "C1 unknown count mismatch")
    require(sum(item["commitment_output_unknown"] and item["condition"] in {2, 3, 4} for item in observations) == 101, "C2-C4 unknown count mismatch")
    print("normative_adjudication_input_verification=PASS")
    print("authority=90 observations=3240 occurrences=7223 UNC=6328 LCR=12671 unknown=102")


if __name__ == "__main__":
    main()
