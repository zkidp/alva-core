#!/usr/bin/env python3
"""Create the additive ALVA V2 formal confirmatory evidence freeze."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
STUDY = REPO / "studies/alva-substrate-studies-v2"
COMPLETE = STUDY / "formal-luna-v2/repair-01/completed-results"
START_HEAD = "951aade3c59c748c8018f6853e4949bd3a697fa5"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def record(path: Path) -> dict:
    return {"path": path.relative_to(REPO).as_posix(), "raw_sha256": sha(path), "size_bytes": path.stat().st_size}


def git_record(commit: str, path: str) -> dict:
    content = subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=REPO)
    return {"commit": commit, "path": path, "raw_sha256": hashlib.sha256(content).hexdigest(), "size_bytes": len(content)}


def main() -> int:
    aggregate = load(OUT / "FORMAL-CONFIRMATORY-ANALYSIS.json")
    validation = load(OUT / "FORMAL-CONFIRMATORY-VALIDATION.json")
    if validation["status"] != "PASS":
        raise RuntimeError("analysis validation must pass before freeze")

    source_paths = [
        COMPLETE / "FORMAL-SESSION-RESULTS-COMPLETE.jsonl",
        COMPLETE / "FORMAL-EXECUTION-COMPLETE-FREEZE.json",
        COMPLETE / "FORMAL-EXECUTION-COMPLETE-VALIDATION.json",
        COMPLETE / "OPERATIVE-FORMAL-RESULT-RESOLVER.json",
        COMPLETE / "RAW-RESPONSE-MANIFEST.json",
        STUDY / "formal-luna-v2/freeze/V2-FORMAL-SCHEDULE.json",
        STUDY / "V2-OPERATIVE-PROTOCOL-RESOLVER.json",
        STUDY / "SS1-V2-PREREG.md",
        STUDY / "SS2-V2-PREREG.md",
        STUDY / "SS3-V2-PREREG.md",
        STUDY / "pre-entropy/V2-STATISTICAL-REQUALIFICATION-RUN-02.json",
        STUDY / "deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
        STUDY / "deterministic-universe/SS2-V2R1-MEMBERSHIP-FREEZE.json",
        STUDY / "deterministic-universe/SS3-V2R1-MEMBERSHIP-FREEZE.json",
        REPO / "studies/ss1-agent-io-economy/SS1-ENDPOINTS-AND-ESTIMANDS.md",
        REPO / "studies/ss2-semantic-guidance/SS2-ENDPOINTS-AND-ESTIMANDS.md",
        REPO / "studies/ss2-semantic-guidance/SS2-MECHANISM-MEASURES.md",
    ]
    ss3_membership = load(STUDY / "deterministic-universe/SS3-V2R1-MEMBERSHIP-FREEZE.json")
    ss3_formal_ids = sorted(item["candidate_id"] for item in ss3_membership["memberships"] if item["membership"] == "FORMAL")
    source_paths.extend(sorted((COMPLETE / "integration-state").glob("*.json")))
    source_paths.extend(
        STUDY / f"deterministic-universe/frozen-universe/candidates/SS3-V2/{candidate_id.replace('SS3-V2R1', 'SS3-V2')}/TRANSFORMATION.json"
        for candidate_id in ss3_formal_ids
    )
    historical_git_sources = [
        git_record("ac996a6d7b48e817104ca979e10ad959f87c0ac2", "studies/ss1-agent-io-economy/SS1-ENDPOINTS-AND-ESTIMANDS.md"),
        git_record("0b1cefed5e886d873b55268d591c68b384cf4b9b", "studies/ss2-semantic-guidance/SS2-ENDPOINTS-AND-ESTIMANDS.md"),
        git_record("0b1cefed5e886d873b55268d591c68b384cf4b9b", "studies/ss2-semantic-guidance/SS2-MECHANISM-MEASURES.md"),
        git_record("f9d43381a1486acd33b9808ec77fdba7a8172ab0", "studies/ss3-transactional-substrate/SS3-ENDPOINTS-AND-DISPOSITIONS.md"),
    ]
    artifact_names = [
        ".gitattributes",
        "ANALYSIS-RUNTIME.json",
        "FORMAL-CONFIRMATORY-ANALYSIS.ipynb",
        "FORMAL-CONFIRMATORY-ANALYSIS.json",
        "FORMAL-CONFIRMATORY-ANALYSIS.md",
        "FORMAL-CONFIRMATORY-TASK-LEVEL.jsonl",
        "FORMAL-CONFIRMATORY-VALIDATION.json",
        "FORMAL-CONFIRMATORY-VALIDATION.md",
        "SS1-FORMAL-CONFIRMATORY-ANALYSIS.json",
        "SS2-FORMAL-CONFIRMATORY-ANALYSIS.json",
        "SS3-FORMAL-CONFIRMATORY-ANALYSIS.json",
        "build_analysis_notebook.py",
        "compute_formal_confirmatory_analysis.py",
        "freeze_evidence.py",
        "validate_formal_confirmatory_analysis.py",
        "verify_evidence_freeze.py",
    ]
    artifact_paths = [OUT / name for name in artifact_names]
    missing = [path.name for path in artifact_paths if not path.exists()]
    if missing:
        raise RuntimeError(f"missing artifacts: {missing}")

    freeze = {
        "analysis_start": {"branch": "codex/v2-formal-execution-repair-resume", "head": START_HEAD},
        "confirmatory_analysis": "COMPLETE",
        "derived_artifact_hashes": {path.name: sha(path) for path in artifact_paths if path.suffix not in {".py"}},
        "evidence_as_of_utc": aggregate["evidence_as_of_utc"],
        "frozen_completed_session_results_sha256": sha(source_paths[0]),
        "model_calls": 0,
        "overall_disposition": aggregate["overall_disposition"],
        "post_hoc_threshold_changes": 0,
        "schema_version": "alva-v2-formal-confirmatory-evidence-freeze-v1",
        "studies": aggregate["studies"],
        "validation_status": validation["status"],
    }
    freeze_path = OUT / "FORMAL-CONFIRMATORY-EVIDENCE-FREEZE.json"
    dump(freeze_path, freeze)

    manifest_artifacts = artifact_paths + [freeze_path]
    manifest = {
        "analysis_start_head": START_HEAD,
        "artifacts": [record(path) for path in manifest_artifacts],
        "evidence_as_of_utc": aggregate["evidence_as_of_utc"],
        "model_calls": 0,
        "schema_version": "alva-v2-formal-confirmatory-evidence-manifest-v1",
        "historical_git_sources": historical_git_sources,
        "sources": [record(path) for path in source_paths],
        "status": "FROZEN",
    }
    manifest_path = OUT / "EVIDENCE-MANIFEST.json"
    dump(manifest_path, manifest)

    checksum_paths = sorted(manifest_artifacts + [manifest_path], key=lambda path: path.name)
    (OUT / "SHA256SUMS").write_text(
        "".join(f"{sha(path)}  {path.name}\n" for path in checksum_paths), encoding="utf-8", newline="\n"
    )
    print(json.dumps({"status": "FROZEN", "artifacts": len(checksum_paths), "overall": aggregate["overall_disposition"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
