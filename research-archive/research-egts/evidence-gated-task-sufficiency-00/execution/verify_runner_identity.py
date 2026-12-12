#!/usr/bin/env python3
"""00A runner identity verifier (DRAFT).

Verifies:
  1. local run_00a.py bytes == committed bytes (git show HEAD)
  2. if execution/RUNNER-FREEZE.md exists in the committed tree:
       committed runner SHA == runner_sha256 pinned in the freeze record
       AND the freeze record contains the runner-freeze authorization
       token
  otherwise reports "runner freeze record absent" (freeze not yet
  authorized). Fail-closed; never trusts strings.

The runner itself contains no self-SHA; the pin lives in the external
freeze record, so freezing does NOT modify the runner bytes.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent.parent
RUNNER_REL = "evidence-gated-task-sufficiency-00/execution/run_00a.py"
FREEZE_REL = "evidence-gated-task-sufficiency-00/execution/RUNNER-FREEZE.md"
LOCAL = Path(__file__).resolve().parent / "run_00a.py"
AUTH_TOKEN = "NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_FREEZE_AUTHORIZED"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_show(rel: str) -> bytes:
    p = subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
    )
    if p.returncode != 0:
        raise RuntimeError(f"git show HEAD:{rel} failed")
    return p.stdout


def main() -> int:
    local = LOCAL.read_bytes()
    committed = git_show(RUNNER_REL)
    lh, ch = sha256_hex(local).upper(), sha256_hex(committed).upper()
    print(f"local    : {lh}")
    print(f"committed: {ch}")
    if lh != ch:
        print("FAIL: local runner bytes != committed runner bytes")
        return 1
    print("local == committed: PASS")

    try:
        freeze_text = git_show(FREEZE_REL).decode("utf-8")
    except RuntimeError:
        print("runner freeze record: ABSENT (runner freeze not yet authorized)")
        print("RUNNER-IDENTITY-VERIFY=PASS (local==committed only)")
        return 0

    if AUTH_TOKEN not in freeze_text:
        print("FAIL: RUNNER-FREEZE.md missing authorization token")
        return 1
    m = re.search(r"runner_sha256\s*[:=]\s*([0-9a-fA-F]{64})", freeze_text)
    if not m:
        print("FAIL: RUNNER-FREEZE.md missing runner_sha256 pin")
        return 1
    pin = m.group(1).upper()
    if ch != pin:
        print(f"FAIL: committed runner SHA {ch} != frozen pin {pin}")
        return 1
    print("committed == frozen pin: PASS")
    print("RUNNER-IDENTITY-VERIFY=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
