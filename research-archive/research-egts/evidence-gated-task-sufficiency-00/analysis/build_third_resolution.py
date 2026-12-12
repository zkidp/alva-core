#!/usr/bin/env python3
"""Build 00A third-resolution records from the frozen comparison and the
third-adjudicator DECISIONS work file. Fail-closed validation."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent.parent
NA = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "normative-adjudication"
OUT = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "third-resolution"
WORK = OUT / "_work"

UNC_LABELS = {"UNC_YES", "UNC_NO_LICENSED", "UNC_NO_NOT_NORMATIVE", "UNC_UNRESOLVED"}
LCR_LABELS = {"RECOVERS", "DOES_NOT_RECOVER", "LCR_UNRESOLVED"}


def sha256_text(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> int:
    sys.path.insert(0, str(WORK))
    from decisions import DECISIONS  # type: ignore

    cmp = json.loads((NA / "PRE-RESOLUTION-COMPARISON.json").read_text(encoding="utf-8"))
    items = cmp["disagreements"]
    if len(items) != 2657:
        print(f"FAIL: expected 2657 disagreements, found {len(items)}")
        return 1
    unc_records, lcr_records = [], []
    used = set()
    for it in items:
        unit = it["unit"]
        uid = unit["unit_id"]
        if uid not in DECISIONS:
            print(f"FAIL: missing decision for {uid}")
            return 1
        if uid in used:
            print(f"FAIL: duplicate unit {uid}")
            return 1
        used.add(uid)
        d = DECISIONS[uid]
        label = d["decision"]
        if it["kind"] == "UNC":
            if label not in UNC_LABELS:
                print(f"FAIL: illegal UNC label {label} for {uid}")
                return 1
            unc_records.append({
                "unit_id": uid,
                "decision": label,
                "disposition": d["disposition"],
                "rationale": d["rationale"],
            })
        else:
            if label not in LCR_LABELS:
                print(f"FAIL: illegal LCR label {label} for {uid}")
                return 1
            lcr_records.append({
                "unit_id": uid,
                "decision": label,
                "disposition": d["disposition"],
                "rationale": d["rationale"],
            })
    if len(unc_records) != 1410 or len(lcr_records) != 1247:
        print(f"FAIL: counts UNC={len(unc_records)} LCR={len(lcr_records)}")
        return 1
    # order must match the frozen comparison order
    cmp_ids = [it["unit"]["unit_id"] for it in items]
    rec_ids = [r["unit_id"] for r in (unc_records + lcr_records)]
    if rec_ids != cmp_ids:
        print("FAIL: resolution order does not match frozen comparison order")
        return 1
    # input pins
    record = {
        "schema_version": 1,
        "resolution_id": "THIRD_RESOLUTION_00A_UNC_LCR",
        "status": "RESOLVED",
        "adjudicator_1_sha256": cmp["adjudicator_1_sha256"],
        "adjudicator_2_sha256": cmp["adjudicator_2_sha256"],
        "comparison_sha256": sha256_text(NA / "PRE-RESOLUTION-COMPARISON.json"),
        "instructions_sha256": sha256_text(NA / "ADJUDICATION-INSTRUCTIONS.md"),
        "workload_authority_sha256": sha256_text(NA / "WORKLOAD-AUTHORITY.json"),
        "unc_units_sha256": sha256_text(NA / "UNC-UNITS.json"),
        "lcr_units_sha256": sha256_text(NA / "LCR-UNITS.json"),
        "initial_records_consulted": "YES (both, as required)",
        "supporting_material_consulted": "NO",
        "unc_disagreement_count": 1410,
        "lcr_disagreement_count": 1247,
        "unc_records": unc_records,
        "lcr_records": lcr_records,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESOLUTION-RECORDS.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("RESOLUTION-RECORDS.json written:", len(unc_records) + len(lcr_records), "records")
    print("RESOLUTION-RECORDS.json sha256:", sha256_text(OUT / "RESOLUTION-RECORDS.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
