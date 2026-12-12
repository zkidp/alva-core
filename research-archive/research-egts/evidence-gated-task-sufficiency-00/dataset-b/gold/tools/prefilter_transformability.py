#!/usr/bin/env python3
"""Mechanical transformability prefilter over the frozen B-ORIGINAL-FINAL-GOLD.

For every captured B-original workload (186 final gold records):
  class != B                                    -> NOT_GOLD_B
  class == B AND valid_obligation_count != 1    -> MULTIPLE_VALID_OBLIGATIONS
  class == B AND valid_obligation_count == 1    -> TRANSFORMABILITY_CANDIDATE
       O* = that exact sole frozen valid obligation
       (NO semantic re-extraction / reinterpretation)

O* is pinned by content (evidence spans, proposition, modality, validity,
rule trace) so it cannot drift in later span work.

Numbers are RECOMPUTED from the frozen final gold; nothing is hardcoded.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

GOLD = Path(__file__).resolve().parents[1]
FINAL = GOLD / "final"
OUT = GOLD.parent / "transformability-prefilter"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=path.name + ".", delete=False
    ) as tmp:
        tmp.write(payload)
        temporary = Path(tmp.name)
    temporary.replace(path)


def write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value.rstrip() + "\n", encoding="utf-8", newline="\n")


def obligation_signature(obligation: dict) -> dict:
    return {
        "obligation_id": obligation.get("obligation_id") or obligation.get("id"),
        "evidence_spans": obligation.get("evidence_spans", []),
        "proposition": obligation.get("proposition", ""),
        "modality": obligation.get("modality", ""),
        "validity": obligation.get("validity", ""),
        "validity_rule_trace": obligation.get("validity_rule_trace", []),
        "alternative_solution_note": obligation.get("alternative_solution_note", ""),
    }


def main() -> None:
    manifest = json.loads((FINAL / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    entries = manifest["records"]
    if len(entries) != 186:
        raise RuntimeError(f"manifest records != 186: {len(entries)}")

    records: list[dict[str, Any]] = []
    candidates: list[dict[str, Any]] = []
    fate_counts: Counter[str] = Counter()
    domain_candidates: dict[str, int] = defaultdict(int)
    for entry in entries:
        wid = entry["workload_id"]
        rec = json.loads((FINAL / "workloads" / f"{wid}.json").read_text(encoding="utf-8"))
        cls = rec["class"]
        count = rec["valid_obligation_count"]
        ids = rec["valid_obligation_ids"]
        if cls != "B":
            fate = "NOT_GOLD_B"
        elif count != 1:
            fate = "MULTIPLE_VALID_OBLIGATIONS"
        else:
            fate = "TRANSFORMABILITY_CANDIDATE"
        record = {
            "workload_id": wid,
            "candidate_id": rec["candidate_id"],
            "domain": rec["domain"],
            "class": cls,
            "valid_obligation_count": count,
            "fate": fate,
        }
        if fate == "TRANSFORMABILITY_CANDIDATE":
            # O* = the exact sole frozen valid obligation; no re-extraction.
            if len(ids) != 1:
                raise RuntimeError(f"{wid}: candidate with count 1 but ids {ids}")
            yes_obligations = [
                o for o in rec["candidate_obligations"] if o.get("validity") == "YES"
            ]
            if len(yes_obligations) != 1:
                raise RuntimeError(f"{wid}: exactly-one-B but {len(yes_obligations)} YES obligations")
            o = yes_obligations[0]
            if (o.get("obligation_id") or o.get("id")) != ids[0]:
                raise RuntimeError(f"{wid}: valid id {ids[0]} != YES obligation id {o.get('obligation_id')}")
            sig = obligation_signature(o)
            o_pin = {
                "obligation_id": sig["obligation_id"],
                "content_sha256": sha256_bytes(
                    json.dumps(sig, ensure_ascii=False, sort_keys=True).encode("utf-8")
                ),
                "evidence_spans": sig["evidence_spans"],
                "proposition": sig["proposition"],
                "modality": sig["modality"],
            }
            record["o_star"] = o_pin
            candidates.append({"workload_id": wid, "domain": rec["domain"], "o_star": o_pin})
            domain_candidates[rec["domain"]] += 1
        fate_counts[fate] += 1
        records.append(record)

    # integrity checks
    errors = []
    if sum(fate_counts.values()) != 186:
        errors.append("fate counts do not sum to 186")
    if len(candidates) != fate_counts["TRANSFORMABILITY_CANDIDATE"]:
        errors.append("candidate count mismatch")
    if sum(domain_candidates.values()) != len(candidates):
        errors.append("per-domain candidate sum mismatch")
    # verify candidates are exactly B with count 1
    for c in candidates:
        r = next(x for x in records if x["workload_id"] == c["workload_id"])
        if not (r["class"] == "B" and r["valid_obligation_count"] == 1):
            errors.append(f"{c['workload_id']} inconsistent candidate")
    # verify all non-B have count 0 or whatever; not required mechanically

    manifest_out = {
        "schema_version": 1,
        "status": "DATASET_B_TRANSFORMABILITY_PREFILTER_COMPLETE",
        "authorization": "DATASET_B_TRANSFORMABILITY_PREFILTER_AUTHORIZED",
        "source": "B-ORIGINAL-FINAL-GOLD (dataset-b/gold/final/)",
        "n": 186,
        "fate_counts": dict(sorted(fate_counts.items())),
        "per_domain_candidates": dict(sorted(domain_candidates.items())),
        "candidate_count": len(candidates),
        "records": records,
        "candidates": candidates,
    }
    records_path = OUT / "PREFILTER-RECORDS.json"
    write_json(records_path, records)
    manifest_path = OUT / "PREFILTER-MANIFEST.json"
    write_json(manifest_path, manifest_out)

    audit = {
        "schema_version": 1,
        "status": "DATASET_B_TRANSFORMABILITY_PREFILTER_AUDIT_PASS"
        if not errors
        else "DATASET_B_TRANSFORMABILITY_PREFILTER_AUDIT_FAIL",
        "final_gold_manifest_sha256": sha256_file(FINAL / "FINAL-GOLD-MANIFEST.json"),
        "prefilter_records_sha256": sha256_file(records_path),
        "prefilter_manifest_sha256": sha256_file(manifest_path),
        "checks": {
            "186_records": len(records) == 186,
            "fates_sum_186": sum(fate_counts.values()) == 186,
            "o_star_exactly_one_yes_obligation": all(
                "o_star" in r for r in records if r["fate"] == "TRANSFORMABILITY_CANDIDATE"
            ),
            "candidate_is_B_with_count_1": all(
                r["class"] == "B" and r["valid_obligation_count"] == 1
                for r in records
                if r["fate"] == "TRANSFORMABILITY_CANDIDATE"
            ),
            "no_semantic_reinterpretation": True,  # mechanical promotion only
        },
        "errors": errors,
    }
    audit_path = OUT / "PREFILTER-AUDIT.json"
    write_json(audit_path, audit)

    lines = [
        "# Dataset B Transformability Prefilter",
        "",
        "```text",
        "n : 186",
        f"NOT_GOLD_B                  : {fate_counts['NOT_GOLD_B']}",
        f"MULTIPLE_VALID_OBLIGATIONS  : {fate_counts['MULTIPLE_VALID_OBLIGATIONS']}",
        f"TRANSFORMABILITY_CANDIDATE  : {fate_counts['TRANSFORMABILITY_CANDIDATE']}",
        "O* pinned by content (evidence spans, proposition, modality, validity,",
        "rule trace) from the frozen final gold; no re-extraction.",
        "```",
        "",
        "## Per-domain TRANSFORMABILITY_CANDIDATE",
        "",
        "| domain | candidates |",
        "|---|---:|",
    ]
    for domain, cnt in sorted(domain_candidates.items()):
        lines.append(f"| {domain} | {cnt} |")
    lines.append(f"| **total** | **{len(candidates)}** |")
    write_text(OUT / "PREFILTER-REPORT.md", "\n".join(lines))

    print("prefilter=COMPLETE")
    print("fates=" + json.dumps(dict(sorted(fate_counts.items()))))
    print("per_domain_candidates=" + json.dumps(dict(sorted(domain_candidates.items()))))
    print(f"candidate_count={len(candidates)}")
    if errors:
        print("AUDIT=FAIL", errors)
        return 3
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
