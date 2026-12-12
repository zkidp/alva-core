#!/usr/bin/env python3
"""Audit ALLOWED-INPUT-MANIFEST pinned prospective-input pins (Correction 01).

For each repo-local pinned file, compare the manifest-recorded pin against
the canonical git-blob bytes at commit 4714f0f7 (LF) and the CRLF transport
representation. Classify as MATCH_LF / LINE_ENDING_ONLY / STALE_PIN.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


CANONICAL_COMMIT = "4714f0f7beed38a220cf4b18b2f9bec65101760f"
PREFIX = "exp5-selective-semantic-leverage/"
MANIFEST = Path("exp5-selective-semantic-leverage/ALLOWED-INPUT-MANIFEST.json")

PINNED_FILES = [
    "E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE.md",
    "E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json",
    "TASK-SLOT-MANIFEST.json",
    "CANDIDATE-ID-MANIFEST.json",
    "DOMAIN-CATALOG.json",
    "DOMAIN-POOL-MANIFEST.json",
    "TASK-STATEMENT-SCHEMA.json",
    "GATE-CHECKER-SPEC.md",
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def audit() -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    pins = manifest.get("pinned_prospective_inputs", {})
    rows = []
    for path in PINNED_FILES:
        blob = subprocess.run(
            ["git", "cat-file", "blob", f"{CANONICAL_COMMIT}:{PREFIX}{path}"],
            capture_output=True,
            check=True,
        ).stdout
        lf = sha256(blob)
        crlf = sha256(blob.replace(b"\n", b"\r\n"))
        blob_id = subprocess.run(
            ["git", "rev-parse", f"{CANONICAL_COMMIT}:{PREFIX}{path}"],
            capture_output=True,
            check=True,
        ).stdout.decode().strip()
        pin = str(pins.get(path, "")).lower()
        if pin == lf:
            cls = "MATCH_LF"
        elif pin == crlf:
            cls = "LINE_ENDING_ONLY"
        else:
            cls = "STALE_PIN"
        rows.append(
            {
                "path": path,
                "original_manifest_pin": pin,
                "canonical_commit": CANONICAL_COMMIT,
                "canonical_git_blob_object_id": blob_id,
                "canonical_blob_raw_sha256": lf,
                "crlf_sha256": crlf,
                "discrepancy_class": cls,
                "normalized_content_match": blob.replace(b"\r\n", b"\n") == blob,
            }
        )
    return {"canonical_commit": CANONICAL_COMMIT, "files": rows}


if __name__ == "__main__":
    import sys
    result = audit()
    out = Path("exp5-selective-semantic-leverage/ALLOWED-INPUT-MANIFEST-PIN-AUDIT.json")
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for row in result["files"]:
        print(f"{row['path']:46s} {row['discrepancy_class']:16s} "
              f"pin={row['original_manifest_pin'][:10]} "
              f"LF={row['canonical_blob_raw_sha256'][:10]} "
              f"CRLF={row['crlf_sha256'][:10]}")
