#!/usr/bin/env python3
"""Prove regeneration stability and freeze every SS2 G1 artifact hash."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent
G1 = ROOT / "g1"
REPO = STUDY.parents[1]
CORE_COMMIT = "c4bcfb8c092a2e54736b7d7955a63e5dc2d72566"
SOURCE_SHA = "16c7f6b4561c66b6cd9eed0a2139198373d676f16d27f6b8610bf8e8e8915ebd"
BINARY_SHA = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def generated_paths() -> list[Path]:
    return sorted([
        G1 / "SS2-PLAIN-SERIALIZER-SCHEMA.json",
        G1 / "SS2-STRUCTURED-EQUIVALENT-SERIALIZER-SCHEMA.json",
        G1 / "SS2-REPAIR-CLOSURE-SCHEMA.json",
        G1 / "SS2-REPAIR-CLOSURE-ALLOWED-INPUT-MANIFEST.json",
        G1 / "SS2-G1-REHEARSAL-DIAGNOSTICS.json",
        G1 / "SS2-G1-MECHANICAL-AUDIT.json",
        *list((G1 / "rehearsal").glob("*/*")),
    ])


before = {path.relative_to(STUDY).as_posix(): sha(path) for path in generated_paths()}
subprocess.run([sys.executable, str(ROOT / "generate_ss2_g1.py")], cwd=ROOT, check=True, capture_output=True)
after = {path.relative_to(STUDY).as_posix(): sha(path) for path in generated_paths()}
regeneration = {
    "schema_version": "ss2-g1-regeneration-evidence-v1",
    "status": "PASS_BYTE_IDENTICAL" if before == after else "HOLD_REGENERATION_DRIFT",
    "generated_artifact_count": len(after),
    "before_raw_sha256": before,
    "after_raw_sha256": after,
    "candidate_scientific_content": 0,
    "model_calls": 0,
}
dump(G1 / "SS2-G1-REGENERATION-EVIDENCE.json", regeneration)
if before != after:
    raise SystemExit("HOLD_SS2_G1_REGENERATION_DRIFT")

excluded = {G1 / "SS2-G1-FREEZE.json", G1 / "SS2-G1-VALIDATION.json"}
files = []
for path in ROOT.rglob("*"):
    if not path.is_file() or path in excluded or "__pycache__" in path.parts or path.suffix == ".pyc":
        continue
    files.append(path)
for relative in (
    "SS2-DIAGNOSTIC-ATOM-SCHEMA.json", "SS2-INFORMATION-EQUIVALENCE-CONTRACT.md",
    "SS2-REPAIR-CLOSURE-SPEC.md", "SS2-TREATMENT-FIDELITY-ADMISSION.md",
):
    files.append(STUDY / relative)
artifact_hashes = {path.relative_to(STUDY).as_posix(): sha(path) for path in sorted(set(files))}
freeze = {
    "schema_version": "ss2-g1-implementation-freeze-v1",
    "status": "FROZEN_PASS",
    "implementation_parent_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip(),
    "core_repository": "zkidp/alva-core",
    "core_branch": "codex/core-substrate-v1",
    "core_commit": CORE_COMMIT,
    "source_archive_sha256": SOURCE_SHA,
    "linux_binary_sha256": BINARY_SHA,
    "binary_version": "alva 0.14.1-preview.2",
    "build_image": "rust:1.89-bullseye@sha256:8f72d971a31b278cebdb2eb64a44c3900ff27c716a4ef6f4db05946d10c9ae4e",
    "execution_image": "python:3.12-slim@sha256:78387bc3881b8273120a12ebe6c1ab22b018ccc2c9adf565ae1ac9b536e184ea",
    "artifact_count": len(artifact_hashes),
    "artifact_raw_sha256": artifact_hashes,
    "candidate_scientific_content": 0,
    "model_calls": 0,
    "g2": "NOT_AUTHORIZED_BY_THIS_FREEZE",
    "g3": "NOT_AUTHORIZED",
    "pilot": "NOT_AUTHORIZED",
    "formal": "NOT_AUTHORIZED",
}
dump(G1 / "SS2-G1-FREEZE.json", freeze)
print(json.dumps({"status": freeze["status"], "artifact_count": freeze["artifact_count"], "freeze_sha256": sha(G1 / "SS2-G1-FREEZE.json")}, indent=2))
