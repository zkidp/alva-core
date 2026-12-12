#!/usr/bin/env python3
"""Validate one independent condition-blind UNC/LCR initial record."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


EXPECTED = {
    "instruction_sha256": "9d52d71f518cdf221cb88e4e0794de26e89adcdda010ae5f6362aff5416ecfc1",
    "workload_authority_sha256": "df4328bac8e36f497e7f66aacba1b554fcef364b2999ca55de77752ae3f56b00",
    "unc_units_sha256": "29925bb5d12901da3d0609643cb07bf7f5ba5d746fc0c2c33a5116273ecbf1f7",
    "lcr_units_sha256": "e563ef82718c7814ca58d39b30eace93f026ab7712140201c6d1e1eaf1dc1353",
}
UNC = {"UNC_YES", "UNC_NO_LICENSED", "UNC_NO_NOT_NORMATIVE", "UNC_UNRESOLVED"}
LCR = {"RECOVERS", "DOES_NOT_RECOVER", "LCR_UNRESOLVED"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    parser.add_argument("--study-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.study_root.resolve()
    directory = root / "model-results" / "final-20260826" / "normative-adjudication"
    record = json.loads(args.record.read_text(encoding="utf-8"))
    unc_units = json.loads((directory / "UNC-UNITS.json").read_text(encoding="utf-8"))["units"]
    lcr_units = json.loads((directory / "LCR-UNITS.json").read_text(encoding="utf-8"))["units"]
    actual = {
        "instruction_sha256": sha256(directory / "ADJUDICATION-INSTRUCTIONS.md"),
        "workload_authority_sha256": sha256(directory / "WORKLOAD-AUTHORITY.json"),
        "unc_units_sha256": sha256(directory / "UNC-UNITS.json"),
        "lcr_units_sha256": sha256(directory / "LCR-UNITS.json"),
    }
    require(actual == EXPECTED, "local frozen input hash mismatch")
    require(record.get("schema_version") == 1, "schema mismatch")
    require(record.get("adjudicator_id") in {"ADJUDICATOR_1", "ADJUDICATOR_2"}, "adjudicator id invalid")
    for key, value in EXPECTED.items():
        require(record.get(key) == value, f"top-level pin mismatch: {key}")
    require(record.get("condition_blind") is True, "condition blindness not affirmed")
    for key in ("other_adjudicator_record_consulted", "occurrence_map_consulted", "supporting_material_consulted"):
        require(record.get(key) == "NO", f"blindness/evidence boundary failed: {key}")
    unc_records = record.get("unc_records")
    lcr_records = record.get("lcr_records")
    require(isinstance(unc_records, list) and len(unc_records) == len(unc_units), "UNC count mismatch")
    require(isinstance(lcr_records, list) and len(lcr_records) == len(lcr_units), "LCR count mismatch")
    require([item.get("unit_id") for item in unc_records] == [item["unit_id"] for item in unc_units], "UNC order mismatch")
    require([item.get("unit_id") for item in lcr_records] == [item["unit_id"] for item in lcr_units], "LCR order mismatch")
    for item in unc_records:
        require(set(item) == {"unit_id", "decision", "rationale"}, f"UNC record keys invalid: {item.get('unit_id')}")
        require(item["decision"] in UNC, f"UNC decision invalid: {item['unit_id']}")
        require(isinstance(item["rationale"], str) and item["rationale"].strip(), f"UNC rationale missing: {item['unit_id']}")
    for item in lcr_records:
        require(set(item) == {"unit_id", "decision", "rationale"}, f"LCR record keys invalid: {item.get('unit_id')}")
        require(item["decision"] in LCR, f"LCR decision invalid: {item['unit_id']}")
        require(isinstance(item["rationale"], str) and item["rationale"].strip(), f"LCR rationale missing: {item['unit_id']}")
    print("normative_initial_validation=PASS")
    print("adjudicator=" + record["adjudicator_id"])
    print("unc=" + json.dumps(dict(sorted(Counter(item["decision"] for item in unc_records).items()))))
    print("lcr=" + json.dumps(dict(sorted(Counter(item["decision"] for item in lcr_records).items()))))


if __name__ == "__main__":
    main()
