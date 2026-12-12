#!/usr/bin/env python3
"""Write the exact additive file set for the SS2 G2 common-path wave."""

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
BASE = "ed5fa0deaf8322f916ed6d557dd7f80e4b8710b0"
PREFIX = "studies/ss2-semantic-guidance/execution-prep/g2/"
OUTPUT = PREFIX + "SS2-G2-CHANGED-FILES.json"


def git(*args: str) -> list[str]:
    completed = subprocess.run(
        ["git", *args], cwd=REPO, capture_output=True, text=True, check=True
    )
    return [line for line in completed.stdout.splitlines() if line]


paths = set(git("diff", "--name-only", BASE, "--"))
paths.update(git("ls-files", "--others", "--exclude-standard"))
paths.add(OUTPUT)
paths = sorted(paths)
outside = [path for path in paths if not path.startswith(PREFIX)]
if outside:
    raise SystemExit(f"HOLD_SS2_G2_NONADDITIVE_PATHS: {outside}")

record = {
    "schema_version": "ss2-g2-exact-changed-files-v1",
    "base_commit": BASE,
    "scope": "ADDITIVE_ONLY",
    "path_prefix": PREFIX,
    "changed_file_count": len(paths),
    "changed_files": paths,
    "g1_frozen_artifacts_modified": 0,
    "ss2_design_or_amendment_modified": 0,
    "candidate_scientific_content": 0,
    "model_calls": 0,
}
(REPO / OUTPUT).write_text(
    json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
)
print(json.dumps(record, indent=2, sort_keys=True))
