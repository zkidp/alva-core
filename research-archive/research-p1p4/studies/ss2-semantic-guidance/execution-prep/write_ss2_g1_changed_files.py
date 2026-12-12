#!/usr/bin/env python3
"""Write the exact source-to-final G1 changed-file inventory."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
BASE = "4d53e8ea0b867cecf277cb46dc697211ba76ad7b"
SELF = "studies/ss2-semantic-guidance/execution-prep/g1/SS2-G1-CHANGED-FILES.json"


def output(*args: str) -> list[str]:
    return subprocess.run(args, cwd=REPO, capture_output=True, text=True, check=True).stdout.splitlines()


paths = sorted(set(output("git", "diff", "--name-only", BASE) + output("git", "ls-files", "--others", "--exclude-standard") + [SELF]))
record = {
    "schema_version": "ss2-g1-changed-files-v1",
    "base_commit": BASE,
    "allowed_root": "studies/ss2-semantic-guidance/execution-prep/",
    "exact_changed_file_count": len(paths),
    "outside_allowed_root": [path for path in paths if not path.startswith("studies/ss2-semantic-guidance/execution-prep/")],
    "files": paths,
}
if record["outside_allowed_root"]:
    raise SystemExit("HOLD_SS2_G1_SCOPE_CONTAMINATION")
(REPO / SELF).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({key: value for key, value in record.items() if key != "files"}, indent=2, sort_keys=True))
