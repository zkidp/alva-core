#!/usr/bin/env python3
"""Write exact additive changed-file manifest for SS2 G3 provisioning."""

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
BASE = "70f3396354e7830328b6cd9e6d7a4811c56dc3cc"
PREFIX = "studies/ss2-semantic-guidance/execution-prep/g3/"
OUTPUT = PREFIX + "SS2-G3-CHANGED-FILES.json"


def git(*args: str) -> list[str]:
    value = subprocess.check_output(["git", *args], cwd=REPO, text=True)
    return [line for line in value.splitlines() if line]


paths = set(git("diff", "--name-only", BASE, "--"))
paths.update(git("ls-files", "--others", "--exclude-standard"))
paths.add(OUTPUT)
paths = sorted(paths)
outside = [path for path in paths if not path.startswith(PREFIX)]
if outside:
    raise SystemExit(f"HOLD_SS2_G3_NONADDITIVE_PATHS: {outside}")
record = {
    "schema_version": "ss2-g3-exact-changed-files-v1", "base_commit": BASE,
    "scope": "ADDITIVE_ONLY", "path_prefix": PREFIX, "changed_file_count": len(paths), "changed_files": paths,
    "g1_g2_frozen_artifacts_modified": 0, "ss2_design_or_amendment_modified": 0,
    "candidate_scientific_content": 0, "model_calls": 0,
}
(REPO / OUTPUT).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(record, indent=2, sort_keys=True))
