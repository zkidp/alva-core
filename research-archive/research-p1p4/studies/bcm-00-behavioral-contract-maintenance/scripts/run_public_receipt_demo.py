#!/usr/bin/env python3
"""Run the receipt prototype against the public diff-match-patch reproduction."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile

STUDY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDY / "prototype"))

from contract_receipt import assert_current, canonical_json, digest_paths, verify


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as td:
        workspace = Path(td) / "workspace"
        shutil.copytree(args.repo, workspace)
        contract_dir = workspace / "bcm_contracts"
        contract_dir.mkdir()
        contract_path = contract_dir / "public_issue_157.py"
        shutil.copy2(STUDY / "cases" / "probes" / "c08_diff_match_patch_linebreak.py", contract_path)
        contract_hash, _ = digest_paths(workspace, ["bcm_contracts/*.py"])
        policy = {
            "schema": "alva.bcm.contract-policy.v1",
            "contract_id": "google-diff-match-patch-157",
            "contract_source": {
                "kind": "PUBLIC_ISSUE_REPRODUCTION",
                "uri": "https://github.com/google/diff-match-patch/issues/157"
            },
            "subject_paths": ["python3/**/*.py", "bcm_contracts/*.py"],
            "contract_paths": ["bcm_contracts/*.py"],
            "authorized_contract_sha256": contract_hash,
            "command": [sys.executable, "bcm_contracts/public_issue_157.py", "."],
            "timeout_seconds": 10
        }
        policy_path = workspace / "policy.json"
        receipt_path = workspace / "receipt.json"
        policy_path.write_bytes(canonical_json(policy))
        first = verify(policy_path, workspace, receipt_path)
        current_before_edit = assert_current(policy_path, workspace, receipt_path)
        source = workspace / "python3" / "diff_match_patch.py"
        source.write_text(source.read_text(encoding="utf-8") + "\n# unrelated development edit\n", encoding="utf-8")
        stale_after_edit = assert_current(policy_path, workspace, receipt_path)

    result = {
        "schema": "alva.bcm.public-receipt-demo.v1",
        "case": "BCM-C08",
        "reference_patch_used": False,
        "runtime_input": "public issue reproduction plus exact pre-change repository",
        "verification_outcome": first["outcome"],
        "evidence_before_edit": current_before_edit["status"],
        "evidence_after_source_edit": stale_after_edit["status"],
        "expected": {
            "verification_outcome": "FAIL",
            "evidence_before_edit": "CURRENT_FAIL",
            "evidence_after_source_edit": "STALE_EVIDENCE"
        }
    }
    result["pass"] = all(result[key] == value for key, value in result["expected"].items())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical_json(result))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
