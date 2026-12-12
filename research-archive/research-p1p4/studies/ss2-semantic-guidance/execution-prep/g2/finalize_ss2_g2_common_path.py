#!/usr/bin/env python3
"""Regenerate and freeze the SS2 G2 common-path rehearsal."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREP = HERE.parent
REPO = PREP.parents[2]
G1_FREEZE = PREP / "g1" / "SS2-G1-FREEZE.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


rehearsal = HERE / "SS2-G2-COMMON-PATH-REHEARSAL.json"
before = sha(rehearsal)
subprocess.run([sys.executable, str(HERE / "run_ss2_g2_common_path.py")], cwd=HERE, check=True, capture_output=True)
after = sha(rehearsal)
if before != after:
    raise SystemExit("HOLD_SS2_G2_COMMON_PATH_REGENERATION_DRIFT")
artifacts = [
    HERE / "run_ss2_g2_common_path.py", HERE / "finalize_ss2_g2_common_path.py",
    HERE / "validate_ss2_g2_common_path.py", HERE / "write_ss2_g2_changed_files.py",
    rehearsal,
]
record = {
    "schema_version": "ss2-g2-common-path-freeze-v1",
    "status": "FROZEN_PASS",
    "implementation_parent_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip(),
    "g1_freeze": {"path": "execution-prep/g1/SS2-G1-FREEZE.json", "raw_sha256": sha(G1_FREEZE)},
    "artifact_raw_sha256": {path.relative_to(PREP.parent).as_posix(): sha(path) for path in artifacts},
    "rehearsal_regeneration": "PASS_BYTE_IDENTICAL",
    "case_count": 40,
    "SS2_G2_COMMON_PATH_REHEARSAL": "FROZEN_PASS",
    "SS2_G2_PER_CANDIDATE_FIDELITY": "PENDING_G3",
    "SS2_G2_OVERALL": "OPEN",
    "candidate_scientific_content": 0, "model_calls": 0,
    "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED",
}
out = HERE / "SS2-G2-COMMON-PATH-FREEZE.json"
out.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"status": record["status"], "freeze_sha256": sha(out), "artifact_count": len(record["artifact_raw_sha256"])}, indent=2))
