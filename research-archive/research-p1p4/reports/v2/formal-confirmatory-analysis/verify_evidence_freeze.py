#!/usr/bin/env python3
"""Fail-closed verification for the ALVA V2 confirmatory evidence freeze."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
START_HEAD = "951aade3c59c748c8018f6853e4949bd3a697fa5"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    manifest = json.loads((OUT / "EVIDENCE-MANIFEST.json").read_text(encoding="utf-8"))
    freeze = json.loads((OUT / "FORMAL-CONFIRMATORY-EVIDENCE-FREEZE.json").read_text(encoding="utf-8"))
    validation = json.loads((OUT / "FORMAL-CONFIRMATORY-VALIDATION.json").read_text(encoding="utf-8"))
    checks = {
        "analysis_start_is_ancestor": subprocess.run(["git", "merge-base", "--is-ancestor", START_HEAD, "HEAD"], cwd=REPO).returncode == 0,
        "freeze_status": manifest["status"] == "FROZEN",
        "model_calls_zero": manifest["model_calls"] == 0 and freeze["model_calls"] == 0,
        "overall_disposition_exact": freeze["overall_disposition"] == "SS1_HOLD_SS2_FAIL_SS3_FAIL",
        "validation_pass": validation["status"] == "PASS" and freeze["validation_status"] == "PASS",
        "threshold_changes_zero": freeze["post_hoc_threshold_changes"] == 0,
    }
    for item in manifest["sources"] + manifest["artifacts"]:
        path = REPO / item["path"]
        checks[f"hash:{item['path']}"] = path.is_file() and sha(path) == item["raw_sha256"] and path.stat().st_size == item["size_bytes"]
    for item in manifest["historical_git_sources"]:
        content = subprocess.check_output(["git", "show", f"{item['commit']}:{item['path']}"], cwd=REPO)
        checks[f"git_hash:{item['commit']}:{item['path']}"] = hashlib.sha256(content).hexdigest() == item["raw_sha256"] and len(content) == item["size_bytes"]
    checksum_entries = {}
    for line in (OUT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        checksum_entries[name] = digest
    expected_names = {Path(item["path"]).name for item in manifest["artifacts"]} | {"EVIDENCE-MANIFEST.json"}
    checks["checksum_names_exact"] = set(checksum_entries) == expected_names
    checks["checksums_exact"] = all((OUT / name).is_file() and sha(OUT / name) == digest for name, digest in checksum_entries.items())
    failed = [name for name, passed in checks.items() if not passed]
    print(json.dumps({"status": "PASS" if not failed else "FAIL", "checks": len(checks), "failed": failed}, indent=2))
    return 0 if not failed else 2


if __name__ == "__main__":
    raise SystemExit(main())
