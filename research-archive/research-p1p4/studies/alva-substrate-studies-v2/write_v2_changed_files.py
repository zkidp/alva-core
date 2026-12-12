#!/usr/bin/env python3
"""Write exact additive file list for the V2 design wave."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
BASE = "0b1cefed5e886d873b55268d591c68b384cf4b9b"
PREFIX = "studies/alva-substrate-studies-v2/"
OUTPUT = PREFIX + "SUBSTRATE-STUDIES-V2-CHANGED-FILES.json"


def git(*args: str):
    return [line for line in subprocess.check_output(["git", *args], cwd=REPO, text=True).splitlines() if line]


paths = set(git("diff", "--name-only", BASE, "--"))
paths.update(git("ls-files", "--others", "--exclude-standard"))
paths.add(OUTPUT)
paths = sorted(paths)
outside = [path for path in paths if not path.startswith(PREFIX)]
if outside:
    raise SystemExit(f"non-additive V2 paths: {outside}")
record = {
    "schema_version": "alva-substrate-studies-v2-changed-files-v1",
    "base_commit": BASE, "scope": "ADDITIVE_ONLY", "changed_file_count": len(paths),
    "changed_files": paths, "historical_study_files_modified": 0,
    "generator_implementation": "NOT_AUTHORIZED", "task_generation": "NOT_AUTHORIZED", "model_calls": 0
}
(REPO / OUTPUT).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(record, indent=2, sort_keys=True))
