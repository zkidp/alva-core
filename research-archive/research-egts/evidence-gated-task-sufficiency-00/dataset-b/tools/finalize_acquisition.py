#!/usr/bin/env python3
"""Finalize Dataset B acquisition: build manifests + freeze/hold record.

Pure derivation from dataset-b/acquisition/sources/S*.json and the capture
root. No issue semantics are read beyond the acquisition-stage fields.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parents[2]
OUTPUT = STUDY / "dataset-b" / "acquisition"
SOURCES = OUTPUT / "sources"
DEFAULT_CAPTURE_ROOT = (
    STUDY.parent.parent / (STUDY.parent.name + "-dataset-b-captures") / "dataset-b"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def md_cell(value: Any) -> str:
    return str(value if value is not None else "").replace("\n", " ").replace("|", "\\|")


def main() -> int:
    capture_root = Path(
        sys.argv[1] if len(sys.argv) > 1 else str(DEFAULT_CAPTURE_ROOT)
    ).resolve()
    records: list[dict[str, Any]] = []
    for path in sorted(SOURCES.glob("S*.json")):
        records.append(json.loads(path.read_text(encoding="utf-8")))
    records.sort(key=lambda r: r["source_order"])

    holds = [r for r in records if r["result"] == "HOLD"]
    if holds:
        terminal = (
            "HOLD_DATASET_B_CAPTURE_INCOMPLETE"
            if holds[0].get("hold_stage", "").startswith("capture")
            else "HOLD_DATASET_B_ACQUISITION_FAILURE"
        )
    elif len(records) == 216:
        terminal = "DATASET_B_ACQUISITION_COMPLETE"
    else:
        terminal = "DATASET_B_ACQUISITION_INCOMPLETE"

    captured = [r for r in records if r["result"] == "CANDIDATE_CAPTURED"]
    no_candidate = [r for r in records if r["result"] == "NO_CANDIDATE"]

    # capture manifest: verify each bundle metadata hash chain
    capture_records: list[dict[str, Any]] = []
    failures: list[str] = []
    for r in captured:
        bundle = capture_root / "bundles" / r["candidate_id"]
        metadata_path = bundle / "CAPTURE-METADATA.json"
        if not metadata_path.is_file():
            failures.append(f"{r['candidate_id']}: missing CAPTURE-METADATA.json")
            continue
        meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        for rel, expected in meta["member_hashes"].items():
            p = bundle / Path(rel)
            if not p.is_file() or sha256_file(p) != expected:
                failures.append(f"{r['candidate_id']}: member hash mismatch {rel}")
        if sha256_file(bundle / "HASHES.sha256") != meta["hashes_sha256"]:
            failures.append(f"{r['candidate_id']}: HASHES.sha256 mismatch")
        capture_records.append(
            {
                "candidate_id": r["candidate_id"],
                "source_order": r["source_order"],
                "domain": r["domain"],
                "order_within_domain": r["order_within_domain"],
                "repository_id": r["repository_id"],
                "canonical_full_name": r["canonical_full_name_at_acquisition"],
                "issue_number": r.get("issue_number"),
                "base_commit_sha": r.get("base_commit_sha"),
                "created_at": r.get("created_at"),
                "partition": r.get("partition"),
                "scan_position": r.get("scan_position"),
                "bundle_manifest_sha256": meta["bundle_manifest_sha256"],
                "repo_tar_uncompressed_sha256": meta["repo_tar_uncompressed_sha256"],
                "semantic_contents_interpreted": "NO",
            }
        )

    write_json(OUTPUT / "CANDIDATE-MANIFEST.json", records)
    write_json(OUTPUT / "CAPTURE-MANIFEST.json", capture_records)

    lines = [
        "# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Dataset B Acquisition",
        "",
        "```text",
        f"terminal : {terminal}",
        "sources scanned      : %d / 216" % len(records),
        "candidates captured  : %d" % len(captured),
        "no_candidate         : %d" % len(no_candidate),
        "infrastructure HOLD  : %d" % len(holds),
        "capture verification : %s" % ("PASS" if not failures else "FAIL"),
        "```",
        "",
        "## Per-domain captured candidates",
        "",
        "| domain | captured | no_candidate | total |",
        "|---|---:|---:|---:|",
    ]
    domains = sorted({r["domain"] for r in records})
    for d in domains:
        dd = [r for r in records if r["domain"] == d]
        lines.append(
            "| %s | %d | %d | %d |"
            % (
                md_cell(d),
                sum(1 for r in dd if r["result"] == "CANDIDATE_CAPTURED"),
                sum(1 for r in dd if r["result"] == "NO_CANDIDATE"),
                len(dd),
            )
        )
    if failures:
        lines += ["", "## Capture verification failures", ""]
        lines += [f"- {f}" for f in failures]
    lines += [
        "",
        "## Candidate manifest (all 216 sources)",
        "",
        "| order | domain | slug | repository_id | result | reason/issue |",
        "|---|---:|---|---:|---|---|",
    ]
    for r in records:
        lines.append(
            "| %d | %s | `%s` | %s | %s | %s |"
            % (
                r["source_order"],
                md_cell(r["domain"]),
                r["proposed_slug"],
                r["repository_id"],
                r["result"],
                md_cell(r.get("reason") or r.get("issue_number") or ""),
            )
        )
    write_text(OUTPUT / "DATASET-B-ACQUISITION.md", "\n".join(lines))

    freeze_lines = [
        "# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Dataset B Acquisition Freeze",
        "",
        "```text",
        f"terminal : {terminal}",
        f"records  : dataset-b/acquisition/ACQUISITION-TRACE.json",
        f"          dataset-b/acquisition/CANDIDATE-MANIFEST.json",
        f"          dataset-b/acquisition/CAPTURE-MANIFEST.json",
        f"          dataset-b/acquisition/DATASET-B-ACQUISITION.md",
        f"capture root : {capture_root}",
        "```",
        "",
        "## Record hashes",
        "",
        "```text",
    ]
    for name in [
        "ACQUISITION-TRACE.json",
        "CANDIDATE-MANIFEST.json",
        "CAPTURE-MANIFEST.json",
        "DATASET-B-ACQUISITION.md",
    ]:
        freeze_lines.append(
            f"{name} : {sha256_file(OUTPUT / name)}"
        )
    freeze_lines += ["```", ""]
    if holds:
        h = holds[0]
        freeze_lines += [
            "## Infrastructure hold",
            "",
            "```text",
            f"source : S{h['source_order']:03d} {h['proposed_slug']}",
            f"stage  : {h.get('hold_stage')}",
            f"detail : {h.get('hold_detail')}",
            "resume : re-run acquire_dataset_b.py (completed sources are",
            "         preserved; incomplete source is redone deterministically)",
            "```",
            "",
        ]
    else:
        freeze_lines += [
            "## Boundary",
            "",
            "```text",
            "acquisition complete for the frozen 216-repo universe;",
            "next stage: B-original gold-B adjudication -> transformability",
            "-> O/S pair search -> A/C construction -> re-adjudication ->",
            "first 4 valid triplets/domain -> Dataset B gold freeze",
            "model runs : NOT AUTHORIZED",
            "```",
            "",
        ]
    write_text(OUTPUT / "DATASET-B-ACQUISITION-FREEZE.md", "\n".join(freeze_lines))
    print(f"terminal={terminal}")
    print(f"captured={len(captured)} no_candidate={len(no_candidate)} holds={len(holds)}")
    print(f"capture_verification={'PASS' if not failures else 'FAIL'}")
    return 0 if terminal == "DATASET_B_ACQUISITION_COMPLETE" and not failures else 3


if __name__ == "__main__":
    raise SystemExit(main())
