#!/usr/bin/env python3
"""Write the exact changed paths for V2 Reviewer Amendment 01."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
BASE = "00def03acb16689ae9b4484c3fdf0408772703c3"
PREFIX = "studies/alva-substrate-studies-v2/"
OUTPUT = PREFIX + "V2-REVIEWER-AMENDMENT-01-CHANGED-FILES.json"


def git(*args: str):
    return [line for line in subprocess.check_output(["git", *args], cwd=REPO, text=True).splitlines() if line]


paths = set(git("diff", "--name-only", BASE, "--"))
paths.update(git("ls-files", "--others", "--exclude-standard"))
paths.add(OUTPUT)
paths = sorted(paths)
outside = [path for path in paths if not path.startswith(PREFIX)]
if outside:
    raise SystemExit(f"non-amendment paths: {outside}")
record = {
    "schema_version": "alva-substrate-studies-v2-reviewer-amendment-01-changed-files-v1",
    "base_commit": BASE, "scope": "NARROW_REVIEWER_AMENDMENT_01_ONLY",
    "changed_file_count": len(paths), "changed_files": paths,
    "historical_manifests_deleted_or_overwritten": 0,
    "generator_implementation": "NOT_AUTHORIZED", "task_generation": "NOT_AUTHORIZED", "model_calls": 0
}
(REPO / OUTPUT).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(record, indent=2, sort_keys=True))
