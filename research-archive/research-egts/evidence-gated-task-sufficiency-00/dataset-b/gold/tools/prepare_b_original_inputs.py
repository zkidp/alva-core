#!/usr/bin/env python3
"""Prepare the frozen 186-row B-original input manifest (metadata/hash only).

No semantic interpretation is performed: this tool only verifies bundle
identity (member hashes, bundle manifest) and computes deterministic
authoritative-evidence hashes (title bytes, body bytes, issue json bytes)
before any adjudicator reads semantics.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parents[3]
OUTPUT = STUDY / "dataset-b" / "gold"
DEFAULT_CAPTURE_ROOT = (
    STUDY.parent.parent / (STUDY.parent.name + "-dataset-b-captures") / "dataset-b"
)
TRACE = STUDY / "dataset-b" / "acquisition" / "ACQUISITION-TRACE.json"
CAPTURE_MANIFEST = STUDY / "dataset-b" / "acquisition" / "CAPTURE-MANIFEST.json"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    capture_root = Path(
        sys.argv[1] if len(sys.argv) > 1 else str(DEFAULT_CAPTURE_ROOT)
    ).resolve()
    trace = json.loads(TRACE.read_text(encoding="utf-8"))
    captured = [r for r in trace if r["result"] == "CANDIDATE_CAPTURED"]
    captured.sort(key=lambda r: r["source_order"])
    if len(captured) != 186:
        raise RuntimeError(f"expected 186 captured, got {len(captured)}")

    records: list[dict[str, Any]] = []
    for order, rec in enumerate(captured, start=1):
        cid = rec["candidate_id"]
        bundle = capture_root / "bundles" / cid
        metadata = json.loads(
            (bundle / "CAPTURE-METADATA.json").read_text(encoding="utf-8")
        )
        # member hash gate
        for rel, expected in metadata["member_hashes"].items():
            p = bundle / Path(rel)
            if not p.is_file() or sha256_file(p) != expected:
                raise RuntimeError(f"{cid}: member hash mismatch {rel}")
        hashes_path = bundle / "HASHES.sha256"
        if sha256_file(hashes_path) != metadata["hashes_sha256"]:
            raise RuntimeError(f"{cid}: HASHES.sha256 mismatch")

        issue_json_bytes = (bundle / "issue" / "issue.json").read_bytes()
        issue = json.loads(issue_json_bytes.decode("utf-8"))
        body_bytes = (bundle / "issue" / "body.txt").read_bytes()
        title = issue.get("title") or ""
        title_bytes = title.encode("utf-8")

        records.append(
            {
                "workload_id": f"B{order:03d}",
                "candidate_id": cid,
                "source_order": rec["source_order"],
                "domain": rec["domain"],
                "order_within_domain": rec["order_within_domain"],
                "repository": rec["canonical_full_name_at_acquisition"],
                "repository_id": rec["repository_id"],
                "issue_number": rec["issue_number"],
                "base_commit_sha": rec["base_commit_sha"],
                "bundle_manifest_sha256": metadata["bundle_manifest_sha256"],
                "identity_hash_gate": "PASS",
                "member_hash_gate": "PASS",
                "semantic_contents_interpreted_during_preparation": "NO",
                "authoritative_evidence": {
                    "title": title,
                    "title_sha256": sha256_bytes(title_bytes),
                    "title_source": "issue.json#title",
                    "body": issue.get("body") or "",
                    "body_sha256": sha256_bytes(body_bytes),
                    "body_source": "issue/body.txt",
                    "issue_json_sha256": sha256_bytes(issue_json_bytes),
                },
                "supporting_material": {
                    "may_add_normative_commitment": False,
                    "member_hashes": metadata["member_hashes"],
                },
            }
        )

    manifest = {
        "schema_version": 1,
        "authorization": "DATASET_B_B_ORIGINAL_ADJUDICATION_AUTHORIZED",
        "authoritative_evidence_rule": "title/body only",
        "supporting_material_rule": (
            "comments/repository/tests cannot add target-state normative "
            "commitments"
        ),
        "hash_identity_gate": f"PASS_{len(records)}_OF_{len(records)}",
        "semantic_contents_interpreted_during_preparation": "NO",
        "source_capture_manifest_sha256": sha256_file(CAPTURE_MANIFEST),
        "workload_count": len(records),
        "records": records,
    }
    path = OUTPUT / "B-ORIGINAL-INPUT-MANIFEST.json"
    write_json(path, manifest)
    print(f"records={len(records)}")
    print(f"manifest_sha256={sha256_file(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
