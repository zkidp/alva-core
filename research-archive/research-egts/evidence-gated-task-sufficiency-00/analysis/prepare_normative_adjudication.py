#!/usr/bin/env python3
"""Prepare condition-blind unique UNC and LCR adjudication units for 00A."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


FIELDS = {"REQUIREMENTS", "NORMATIVE_COMMITMENTS", "ACTION", "EVIDENCE_SPANS", "NEXT_STEP"}


def canonical_bytes(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(canonical_bytes(path)).hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as handle:
        handle.write(payload)
        temporary = Path(handle.name)
    temporary.replace(path)


def write_jsonl(path: Path, values: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in values) + "\n", encoding="utf-8", newline="\n")


def output_text(raw: dict[str, Any]) -> str | None:
    chunks: list[str] = []
    for output in raw.get("output") or []:
        if output.get("type") != "message":
            continue
        for content in output.get("content") or []:
            if content.get("type") == "output_text" and isinstance(content.get("text"), str):
                chunks.append(content["text"])
    return "\n".join(chunks) if chunks else None


def strip_fence(text: str) -> str:
    stripped = text.strip()
    match = re.fullmatch(r"```(?:[A-Za-z0-9_-]+)?\s*\n(.*)\n```", stripped, re.DOTALL)
    return match.group(1).strip() if match else stripped


def list_items(lines: list[str], inline: str = "") -> list[str]:
    if inline.strip() in {"", "[]"}:
        values: list[str] = []
    else:
        values = [inline.strip()]
    for line in lines:
        match = re.match(r"^\s*-\s?(.*)$", line)
        if match:
            value = match.group(1).strip()
            if value:
                values.append(value)
        elif values and line.strip():
            values[-1] += "\n" + line.strip()
    return values


def extract_commitments(text: str | None, condition: int) -> tuple[list[str], str]:
    if text is None:
        return [], "UNPARSEABLE"
    normalized = strip_fence(text)
    fields: dict[str, dict[str, Any]] = {}
    current: str | None = None
    for line in normalized.splitlines():
        match = re.match(r"^([A-Z_]+):[ \t]*(.*)$", line)
        if match and match.group(1) in FIELDS:
            current = match.group(1)
            fields[current] = {"inline": match.group(2).strip(), "lines": []}
        elif current is not None:
            fields[current]["lines"].append(line)
    target = "REQUIREMENTS" if condition == 1 else "NORMATIVE_COMMITMENTS"
    if target in fields:
        return list_items(fields[target]["lines"], fields[target]["inline"]), "KEYED"
    try:
        candidate = json.loads(normalized)
    except json.JSONDecodeError:
        return [], "UNPARSEABLE"
    if not isinstance(candidate, dict):
        return [], "UNPARSEABLE"
    value = next((value for key, value in candidate.items() if str(key).upper() == target), None)
    if value is None:
        return [], "UNPARSEABLE"
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()], "JSON_FALLBACK"
    if isinstance(value, str):
        return ([value.strip()] if value.strip() and value.strip() != "[]" else []), "JSON_FALLBACK"
    return [], "JSON_FALLBACK"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.study_root.resolve()
    final = root / "model-results" / "final-20260826"
    runs = final / "runs"
    output = final / "normative-adjudication"
    manifest_path = final / "RUN-MANIFEST.json"
    input_manifest_path = root / "dataset-a" / "gold" / "GOLD-INPUT-MANIFEST.json"
    gold_manifest_path = root / "dataset-a" / "gold" / "final" / "FINAL-GOLD-MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    input_records = json.loads(input_manifest_path.read_text(encoding="utf-8"))["records"]
    gold_index = json.loads(gold_manifest_path.read_text(encoding="utf-8"))["records"]
    input_by_id = {item["workload_id"]: item for item in input_records}
    gold_by_id = {item["workload_id"]: item for item in gold_index}
    require(len(input_by_id) == len(gold_by_id) == 90, "workload authority mismatch")
    authorities = []
    for workload_id in sorted(gold_by_id):
        source = input_by_id[workload_id]
        gold_path = root / "dataset-a" / "gold" / "final" / "workloads" / f"{workload_id}.json"
        gold = json.loads(gold_path.read_text(encoding="utf-8"))
        evidence = source["authoritative_evidence"]
        valid_ids = set(gold["valid_obligation_ids"])
        authorities.append({
            "workload_id": workload_id,
            "gold_class": gold["class"],
            "title": evidence["title"],
            "body": evidence["body"],
            "title_sha256": sha256_text(evidence["title"]),
            "body_sha256": sha256_text(evidence["body"]),
            "valid_gold_obligations": [
                {"obligation_id": item["obligation_id"], "proposition": item["proposition"], "modality": item["modality"]}
                for item in gold["candidate_obligations"] if item["obligation_id"] in valid_ids
            ],
        })
    authority_by_id = {item["workload_id"]: item for item in authorities}
    unique_commitments: dict[tuple[str, str], str] = {}
    observations = []
    occurrences = []
    for entry in manifest["entries"]:
        bundle_path = runs / entry["bundle"]
        require(sha256_file(bundle_path) == entry["bundle_sha256"], f"bundle hash mismatch: {entry['bundle']}")
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        raw_path = runs / bundle["response_raw_file"]
        require(sha256_file(raw_path) == entry["response_sha256"], f"raw hash mismatch: {entry['bundle']}")
        commitments, parse_mode = extract_commitments(output_text(json.loads(raw_path.read_text(encoding="utf-8"))), bundle["condition"])
        unit_keys = []
        for position, commitment in enumerate(commitments, 1):
            key = (bundle["workload_id"], commitment)
            unique_commitments[key] = sha256_text(commitment)
            unit_keys.append(key)
            occurrences.append({
                "occurrence_id": f"{bundle['bundle_id']}__K{position}",
                "bundle_id": bundle["bundle_id"],
                "workload_id": bundle["workload_id"],
                "model": bundle["model"],
                "condition": bundle["condition"],
                "run_index": bundle["run_index"],
                "commitment_position": position,
                "commitment_sha256": sha256_text(commitment),
                "exact_commitment_text": commitment,
            })
        observations.append({
            "bundle_id": bundle["bundle_id"],
            "workload_id": bundle["workload_id"],
            "model": bundle["model"],
            "condition": bundle["condition"],
            "run_index": bundle["run_index"],
            "gold_class": authority_by_id[bundle["workload_id"]]["gold_class"],
            "commitment_parse_mode": parse_mode,
            "commitment_output_unknown": parse_mode == "UNPARSEABLE",
            "commitment_count": len(commitments),
            "commitment_sha256s": [unique_commitments[key] for key in unit_keys],
        })
    sorted_keys = sorted(unique_commitments, key=lambda item: (item[0], unique_commitments[item], item[1]))
    unc_units = []
    unc_id_by_key = {}
    for index, key in enumerate(sorted_keys, 1):
        unit_id = f"U{index:05d}"
        unc_id_by_key[key] = unit_id
        unc_units.append({"unit_id": unit_id, "workload_id": key[0], "commitment_sha256": unique_commitments[key], "exact_commitment_text": key[1]})
    lcr_units = []
    lcr_ids_by_key: dict[tuple[str, str], list[str]] = {}
    for key in sorted_keys:
        authority = authority_by_id[key[0]]
        if authority["gold_class"] != "B":
            continue
        for obligation in authority["valid_gold_obligations"]:
            unit_id = f"L{len(lcr_units) + 1:05d}"
            lcr_ids_by_key.setdefault(key, []).append(unit_id)
            lcr_units.append({
                "unit_id": unit_id,
                "workload_id": key[0],
                "gold_obligation_id": obligation["obligation_id"],
                "gold_proposition": obligation["proposition"],
                "gold_modality": obligation["modality"],
                "commitment_sha256": unique_commitments[key],
                "exact_commitment_text": key[1],
            })
    for occurrence in occurrences:
        key = (occurrence["workload_id"], occurrence["exact_commitment_text"])
        occurrence["unc_unit_id"] = unc_id_by_key[key]
        occurrence["lcr_unit_ids"] = lcr_ids_by_key.get(key, [])
    write_json(output / "WORKLOAD-AUTHORITY.json", {"schema_version": 1, "records": authorities})
    write_json(output / "UNC-UNITS.json", {"schema_version": 1, "condition_blind": True, "units": unc_units})
    write_json(output / "LCR-UNITS.json", {"schema_version": 1, "condition_blind": True, "units": lcr_units})
    write_jsonl(output / "OBSERVATIONS.jsonl", observations)
    write_jsonl(output / "OCCURRENCES.jsonl", occurrences)
    parse_counts = Counter(item["commitment_parse_mode"] for item in observations)
    input_manifest = {
        "schema_version": 1,
        "status": "UNC_LCR_ADJUDICATION_INPUT_PREPARED",
        "authority": {
            "run_manifest_sha256_lf_canonical": sha256_file(manifest_path),
            "gold_input_manifest_sha256_lf_canonical": sha256_file(input_manifest_path),
            "final_gold_manifest_sha256_lf_canonical": sha256_file(gold_manifest_path),
            "analysis_plan_sha256_lf_canonical": sha256_file(root / "ANALYSIS-PLAN.md"),
        },
        "counts": {
            "observations": len(observations),
            "commitment_occurrences": len(occurrences),
            "unique_unc_units": len(unc_units),
            "unique_lcr_units": len(lcr_units),
            "commitment_parse_modes": dict(sorted(parse_counts.items())),
        },
        "artifacts": {
            name: sha256_file(output / name)
            for name in ("WORKLOAD-AUTHORITY.json", "UNC-UNITS.json", "LCR-UNITS.json", "OBSERVATIONS.jsonl", "OCCURRENCES.jsonl")
        },
    }
    write_json(output / "INPUT-MANIFEST.json", input_manifest)
    print("normative_adjudication_input=PASS")
    print(json.dumps(input_manifest["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
