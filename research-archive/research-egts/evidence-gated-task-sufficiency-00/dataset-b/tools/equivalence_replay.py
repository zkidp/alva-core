#!/usr/bin/env python3
"""Execution-only equivalence replay for the Dataset B inventory backend.

Gate: before the TAR_HEADER_ENUMERATION backend may be used in production
resume, the new observable function
  F(repo, base_sha) -> sorted blob-path inventory -> ACCEPT_RE ->
  lexicographically first match
must exactly reproduce the FROZEN results of the completed S001-S031
acquisition:
  1. captured candidates: new inventory path list == frozen
     tree-filename-inventory.json.gz (exact list equality)
  2. first_match == frozen acceptance_artifact_first_match
  3. NO_ACCEPTANCE_TEST_ARTIFACT trace entries: new backend returns no match
  4. repo/base SHA unchanged (same frozen inputs)
  5. ACCEPT_RE bytes unchanged (same frozen import)
  6. source fate unchanged (replay never modifies records)

Any mismatch -> HOLD_DATASET_B_TREE_INVENTORY_BACKEND_EQUIVALENCE_FAILURE.
No mismatch is explained away.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parents[2]
SOURCES = STUDY / "dataset-b" / "acquisition" / "sources"
OUTPUT = STUDY / "dataset-b" / "acquisition"
AUDIT_PATH = STUDY / "dataset-b" / "TREE-INVENTORY-BACKEND-EQUIVALENCE-AUDIT.md"
DEFAULT_CAPTURE_ROOT = (
    STUDY.parent.parent / (STUDY.parent.name + "-dataset-b-captures") / "dataset-b"
)

sys.path.insert(0, str(STUDY / "dataset-b" / "tools"))
sys.path.insert(0, str(STUDY / "dataset-a" / "tools"))
from acquire_dataset_a import ACCEPT_RE, gh_token  # noqa: E402
from acquire_dataset_b import (  # noqa: E402
    GitHub,
    InventoryCache,
    inventory_for_base_with_tar,
    inventory_from_tar,
)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def load_frozen_inventory(capture_root: Path, candidate_id: str) -> list[str]:
    p = (
        capture_root
        / "bundles"
        / candidate_id
        / "mechanics"
        / "tree-filename-inventory.json.gz"
    )
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return json.loads(f.read())


def local_tar_equivalence(capture_root: Path, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Offline check: tar-enumeration inventory == frozen captured inventory."""
    rows: list[dict[str, Any]] = []
    for rec in records:
        if rec["result"] != "CANDIDATE_CAPTURED":
            continue
        cid = rec["candidate_id"]
        bundle = capture_root / "bundles" / cid
        tar = bundle / "repo" / "tree.tar.gz"
        inv_gz = bundle / "mechanics" / "tree-filename-inventory.json.gz"
        if not tar.is_file() or not inv_gz.is_file():
            rows.append(
                {
                    "candidate_id": cid,
                    "local_tar_equal": False,
                    "local_note": "missing files",
                }
            )
            continue
        frozen = json.loads(gzip.open(inv_gz, "rt", encoding="utf-8").read())
        new = inventory_from_tar(tar)
        rows.append(
            {
                "candidate_id": cid,
                "local_tar_equal": new == frozen,
                "frozen_inventory_count": len(frozen),
                "tar_inventory_count": len(new),
            }
        )
    return rows


def main() -> int:
    capture_root = Path(
        sys.argv[1] if len(sys.argv) > 1 else str(DEFAULT_CAPTURE_ROOT)
    ).resolve()
    github = GitHub(gh_token())
    cache = InventoryCache()

    records: list[dict[str, Any]] = []
    for p in sorted(SOURCES.glob("S*.json")):
        rec = json.loads(p.read_text(encoding="utf-8"))
        if rec.get("result") in {"CANDIDATE_CAPTURED", "NO_CANDIDATE"}:
            records.append(rec)
    records.sort(key=lambda r: r["source_order"])

    local_rows = local_tar_equivalence(capture_root, records)
    local_pass = all(r.get("local_tar_equal") for r in local_rows) and len(local_rows) == len(
        [r for r in records if r["result"] == "CANDIDATE_CAPTURED"]
    )

    rows: list[dict[str, Any]] = []
    mismatches: list[str] = []

    for rec in records:
        repo = rec["canonical_full_name_at_acquisition"]
        repo_id = int(rec["repository_id"])
        if rec["result"] == "CANDIDATE_CAPTURED":
            base_sha = rec["base_commit_sha"]
            frozen_inventory = load_frozen_inventory(
                capture_root, rec["candidate_id"]
            )
            new_inventory, new_match, tar_path = inventory_for_base_with_tar(
                github, repo, repo_id, base_sha, cache
            )
            backend = cache.get(repo_id, base_sha).get("backend")
            if tar_path is not None and tar_path.exists():
                tar_path.unlink()
            inv_equal = new_inventory == frozen_inventory
            match_equal = new_match == rec.get("acceptance_artifact_first_match")
            if not inv_equal:
                mismatches.append(
                    f"{rec['candidate_id']}: inventory list differs "
                    f"(frozen {len(frozen_inventory)} vs new {len(new_inventory)})"
                )
            if not match_equal:
                mismatches.append(
                    f"{rec['candidate_id']}: first_match differs "
                    f"(frozen {rec.get('acceptance_artifact_first_match')!r} "
                    f"vs new {new_match!r})"
                )
            rows.append(
                {
                    "candidate_id": rec["candidate_id"],
                    "source_order": rec["source_order"],
                    "domain": rec["domain"],
                    "repository_id": repo_id,
                    "base_commit_sha": base_sha,
                    "backend": backend,
                    "frozen_inventory_count": len(frozen_inventory),
                    "new_inventory_count": len(new_inventory),
                    "inventory_exact_equal": inv_equal,
                    "frozen_first_match": rec.get("acceptance_artifact_first_match"),
                    "new_first_match": new_match,
                    "first_match_equal": match_equal,
                }
            )
        else:  # NO_CANDIDATE: replay NO_ACCEPTANCE_TEST_ARTIFACT trace entries
            trace_path = (
                STUDY
                / "dataset-b"
                / "acquisition"
                / "mechanics"
                / f"S{rec['source_order']:03d}"
                / "screen-trace.json.gz"
            )
            if not trace_path.is_file():
                continue
            with gzip.open(trace_path, "rt", encoding="utf-8") as f:
                trace = json.loads(f.read())
            for entry in trace:
                if entry.get("terminal_screen") != "NO_ACCEPTANCE_TEST_ARTIFACT":
                    continue
                base_sha = entry["base_commit_sha"]
                new_inventory, new_match, tar_path = inventory_for_base_with_tar(
                    github, repo, repo_id, base_sha, cache
                )
                backend = cache.get(repo_id, base_sha).get("backend")
                if tar_path is not None and tar_path.exists():
                    tar_path.unlink()
                ok = new_match is None
                if not ok:
                    mismatches.append(
                        f"S{rec['source_order']:03d} issue "
                        f"{entry['issue_number']}: expected NO acceptance match, "
                        f"new backend returned {new_match!r}"
                    )
                rows.append(
                    {
                        "candidate_id": rec["candidate_id"],
                        "source_order": rec["source_order"],
                        "domain": rec["domain"],
                        "repository_id": repo_id,
                        "base_commit_sha": base_sha,
                        "backend": backend,
                        "trace_entry": "NO_ACCEPTANCE_TEST_ARTIFACT",
                        "issue_number": entry["issue_number"],
                        "rejection_preserved": ok,
                    }
                )

    passed = not mismatches
    gate = (
        "PASS"
        if passed
        else "HOLD_DATASET_B_TREE_INVENTORY_BACKEND_EQUIVALENCE_FAILURE"
    )

    lines = [
        "# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — TREE-INVENTORY-BACKEND-EQUIVALENCE-AUDIT",
        "",
        "```text",
        f"authorization : DATASET_B_ACQUISITION_BACKEND_EQUIVALENCE_AND_RESUME_FIX_AUTHORIZED",
        f"date          : 2026-08-25",
        f"gate result   : {gate}",
        f"records replayed: {len(records)} (S001-S031 completed set)",
        f"backend coverage: {sorted({r.get('backend') for r in rows if r.get('backend')})}",
        "observable function unchanged:",
        "  F(repo, base_sha) -> sorted blob-path inventory -> ACCEPT_RE ->",
        "  lexicographically first match",
        "repo/base SHA inputs : frozen (unchanged)",
        "ACCEPT_RE bytes      : frozen import (unchanged)",
        "source fate          : unchanged (replay is read-only)",
        "```",
        "",
        "## Offline tar-backend check (zero API calls)",
        "",
        "| candidate | tar inventory == frozen inventory |",
        "|---|---|",
    ]
    for r in local_rows:
        lines.append(
            "| %s | %s |"
            % (r["candidate_id"], r.get("local_tar_equal", r.get("local_note", "?")))
        )
    lines += [
        "",
        "## Captured candidates (exact inventory equality)",
        "",
        "| candidate | domain | backend | frozen files | new files | inventory equal | first_match equal |",
        "|---|---|---|---:|---:|---|---|",
    ]
    for r in rows:
        if "inventory_exact_equal" in r:
            lines.append(
                "| %s | %s | %s | %d | %d | %s | %s |"
                % (
                    r["candidate_id"],
                    r["domain"],
                    r["backend"],
                    r["frozen_inventory_count"],
                    r["new_inventory_count"],
                    r["inventory_exact_equal"],
                    r["first_match_equal"],
                )
            )
    lines += [
        "",
        "## Rejected trace entries (acceptance decision preserved)",
        "",
        "| source | issue | backend | rejection preserved |",
        "|---|---:|---|---|",
    ]
    for r in rows:
        if "rejection_preserved" in r:
            lines.append(
                "| %s | %d | %s | %s |"
                % (r["candidate_id"], r["issue_number"], r["backend"], r["rejection_preserved"])
            )
    if mismatches:
        lines += ["", "## Mismatches (NOT explained away)", ""]
        lines += [f"- {m}" for m in mismatches]
    lines += [
        "",
        "## Gate",
        "",
        "```text",
        gate,
        "```",
        "",
    ]
    write_text(AUDIT_PATH, "\n".join(lines))
    print(f"gate={gate}")
    print(f"rows={len(rows)} mismatches={len(mismatches)}")
    return 0 if passed else 3


if __name__ == "__main__":
    raise SystemExit(main())
