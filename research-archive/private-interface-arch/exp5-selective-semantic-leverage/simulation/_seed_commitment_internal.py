#!/usr/bin/env python3
"""PROTOCOL-OWNER ONLY: generate the E5 secret seed and write its commitment.

This script must be run by the independent protocol owner, NOT by any author,
reviewer, or execution agent. The seed is printed ONCE for the protocol owner
to retain privately and is never committed. The commitment artifact (SHA-256
only) is written to the repository.

Usage (protocol owner):
    python _seed_commitment_internal.py --write-custody <private-path>

The <private-path> must be OUTSIDE the repository and is the protocol owner's
long-term private custody location.
"""

from __future__ import annotations

import hashlib
import datetime
import json
import os
import argparse
import secrets
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e5_seed_selection as seed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-custody", type=Path, required=True)
    parser.add_argument("--protocol-owner-identity", type=str, required=True)
    args = parser.parse_args()
    custody_path = args.write_custody
    repo_root = Path(__file__).resolve().parents[2]
    exp_root = Path(__file__).resolve().parents[1]
    if custody_path.resolve().is_relative_to(repo_root.resolve()):
        raise SystemExit("custody path must be OUTSIDE the repository")

    # 1) 256-bit seed from OS cryptographic source
    seed_hex = secrets.token_hex(32)
    if len(seed_hex) != 64 or any(c not in "0123456789abcdef" for c in seed_hex):
        raise SystemExit("seed generation failed")

    # 2) private custody file at the protocol-owner-supplied path (outside repo)
    custody_path.parent.mkdir(parents=True, exist_ok=True)
    custody_path.write_text(seed_hex + "\n", encoding="utf-8")
    try:
        user = os.environ.get("USERNAME")
        subprocess.run(
            ["icacls", str(custody_path), "/inheritance:r", "/grant:r", f"{user}:F"],
            capture_output=True,
        )
    except Exception:
        pass

    # 3) commitment artifact bound to the frozen governance files
    commitment = seed.commitment_sha256(seed_hex)
    bound = seed._bound_artifacts(
        governance_packet=exp_root / "E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE.md",
        task_slot_manifest=exp_root / "TASK-SLOT-MANIFEST.json",
        candidate_id_manifest=exp_root / "CANDIDATE-ID-MANIFEST.json",
        domain_catalog=exp_root / "DOMAIN-CATALOG.json",
        domain_pool_manifest=exp_root / "DOMAIN-POOL-MANIFEST.json",
        seed_tool=Path(__file__).resolve().parent / "e5_seed_selection.py",
    )
    payload = {
        "seed_commitment": commitment,
        "commitment_timestamp": datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat(),
        "protocol_owner_identity": args.protocol_owner_identity,
        **bound,
        "bound_governance_freeze_record_sha256": hashlib.sha256(
            (exp_root / "E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json").read_bytes()
        ).hexdigest(),
    }
    out = exp_root / "E5-FORMAL-SELECTION-SEED-COMMITMENT.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # 4) print the seed ONCE for the protocol owner's private retention
    print("SEED (retain privately, never commit or share):")
    print(seed_hex)
    print(f"custody_path: {custody_path}")
    print(f"commitment_sha256: {commitment}")
    print(f"artifact: {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
