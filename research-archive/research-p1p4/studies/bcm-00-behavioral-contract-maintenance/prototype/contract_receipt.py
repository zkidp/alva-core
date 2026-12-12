#!/usr/bin/env python3
"""Revision-bound behavioral verification receipts.

This research-side prototype intentionally does not infer obligations, rank
tests, or maintain a lifecycle ledger.  It runs an explicitly configured
verifier and binds the result to program bytes, contract bytes, and verifier
identity.  Unknown outcomes remain unknown.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Iterable


SCHEMA = "alva.bcm.revision-bound-receipt.v1"
POLICY_SCHEMA = "alva.bcm.contract-policy.v1"


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _expanded_files(root: Path, patterns: Iterable[str]) -> list[Path]:
    files: set[Path] = set()
    for pattern in patterns:
        for path in root.glob(pattern):
            if path.is_file() or path.is_symlink():
                files.add(path)
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())


def digest_paths(root: Path, patterns: Iterable[str]) -> tuple[str, list[str]]:
    hasher = hashlib.sha256()
    names: list[str] = []
    for path in _expanded_files(root, patterns):
        rel = path.relative_to(root).as_posix()
        names.append(rel)
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        if path.is_symlink():
            hasher.update(b"SYMLINK\0")
            hasher.update(os.readlink(path).encode("utf-8"))
        else:
            hasher.update(path.read_bytes())
        hasher.update(b"\0")
    return hasher.hexdigest(), names


def load_policy(path: Path) -> dict[str, Any]:
    policy = json.loads(path.read_text(encoding="utf-8"))
    if policy.get("schema") != POLICY_SCHEMA:
        raise ValueError("unsupported policy schema")
    required = {
        "contract_id",
        "contract_source",
        "subject_paths",
        "contract_paths",
        "authorized_contract_sha256",
        "command",
        "timeout_seconds",
    }
    missing = sorted(required - set(policy))
    if missing:
        raise ValueError(f"missing policy fields: {', '.join(missing)}")
    if not isinstance(policy["command"], list) or not policy["command"]:
        raise ValueError("command must be a nonempty array")
    if not policy["subject_paths"] or not policy["contract_paths"]:
        raise ValueError("subject_paths and contract_paths must be nonempty arrays")
    return policy


def _verifier_identity(command: list[str]) -> dict[str, Any]:
    executable = shutil.which(command[0])
    executable_hash = None
    if executable is not None and Path(executable).is_file():
        executable_hash = sha256_bytes(Path(executable).read_bytes())
    payload = {
        "command": command,
        "resolved_executable": executable,
        "resolved_executable_sha256": executable_hash,
    }
    payload["sha256"] = sha256_bytes(canonical_json(payload))
    return payload


def _receipt_with_digest(payload: dict[str, Any]) -> dict[str, Any]:
    receipt = dict(payload)
    receipt["receipt_sha256"] = sha256_bytes(canonical_json(payload))
    return receipt


def verify(policy_path: Path, workspace: Path, receipt_path: Path) -> dict[str, Any]:
    policy = load_policy(policy_path)
    workspace = workspace.resolve()
    before_revision, subject_files = digest_paths(workspace, policy["subject_paths"])
    contract_digest, contract_files = digest_paths(workspace, policy["contract_paths"])
    verifier = _verifier_identity(policy["command"])
    started = time.time()

    common: dict[str, Any] = {
        "schema": SCHEMA,
        "contract_id": policy["contract_id"],
        "contract_source": policy["contract_source"],
        "source_revision_sha256": before_revision,
        "subject_files": subject_files,
        "contract_sha256": contract_digest,
        "contract_files": contract_files,
        "authorized_contract_sha256": policy["authorized_contract_sha256"],
        "verifier": verifier,
    }

    if contract_digest != policy["authorized_contract_sha256"]:
        result = _receipt_with_digest(
            {**common, "outcome": "SPEC_CHANGED_REVIEW_REQUIRED", "duration_ms": 0}
        )
    elif verifier["resolved_executable"] is None:
        result = _receipt_with_digest(
            {**common, "outcome": "UNKNOWN_UNSUPPORTED", "duration_ms": 0}
        )
    else:
        try:
            completed = subprocess.run(
                policy["command"],
                cwd=workspace,
                capture_output=True,
                timeout=float(policy["timeout_seconds"]),
                check=False,
            )
            after_revision, _ = digest_paths(workspace, policy["subject_paths"])
            after_contract, _ = digest_paths(workspace, policy["contract_paths"])
            stdout = completed.stdout or b""
            stderr = completed.stderr or b""
            if after_revision != before_revision or after_contract != contract_digest:
                outcome = "UNKNOWN_WORKSPACE_MUTATED_DURING_VERIFY"
            elif completed.returncode == 0:
                outcome = "PASS"
            elif completed.returncode == 1:
                outcome = "FAIL"
            else:
                outcome = "UNKNOWN_VERIFIER_ERROR"
            result = _receipt_with_digest(
                {
                    **common,
                    "outcome": outcome,
                    "exit_code": completed.returncode,
                    "duration_ms": round((time.time() - started) * 1000),
                    "stdout_sha256": sha256_bytes(stdout),
                    "stderr_sha256": sha256_bytes(stderr),
                    "stdout_tail_utf8": stdout[-1024:].decode("utf-8", errors="replace"),
                    "stderr_tail_utf8": stderr[-1024:].decode("utf-8", errors="replace"),
                }
            )
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout or b""
            stderr = exc.stderr or b""
            result = _receipt_with_digest(
                {
                    **common,
                    "outcome": "UNKNOWN_TIMEOUT",
                    "duration_ms": round((time.time() - started) * 1000),
                    "stdout_sha256": sha256_bytes(stdout),
                    "stderr_sha256": sha256_bytes(stderr),
                }
            )
        except OSError as exc:
            result = _receipt_with_digest(
                {
                    **common,
                    "outcome": "UNKNOWN_EXECUTION_ERROR",
                    "duration_ms": round((time.time() - started) * 1000),
                    "error_type": type(exc).__name__,
                }
            )

    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_bytes(canonical_json(result))
    return result


def assert_current(policy_path: Path, workspace: Path, receipt_path: Path) -> dict[str, Any]:
    policy = load_policy(policy_path)
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    stored_digest = receipt.get("receipt_sha256")
    receipt_payload = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    if stored_digest != sha256_bytes(canonical_json(receipt_payload)):
        return {"status": "INVALID_RECEIPT_DIGEST"}

    workspace = workspace.resolve()
    current_revision, _ = digest_paths(workspace, policy["subject_paths"])
    current_contract, _ = digest_paths(workspace, policy["contract_paths"])
    if current_contract != policy["authorized_contract_sha256"]:
        return {"status": "SPEC_CHANGED_REVIEW_REQUIRED"}
    if current_revision != receipt.get("source_revision_sha256"):
        return {"status": "STALE_EVIDENCE"}
    current_verifier = _verifier_identity(policy["command"])
    if current_verifier["sha256"] != receipt.get("verifier", {}).get("sha256"):
        return {"status": "VERIFIER_CHANGED_REVERIFY_REQUIRED"}
    outcome = receipt.get("outcome")
    if outcome == "PASS":
        return {"status": "CURRENT_PASS"}
    if outcome == "FAIL":
        return {"status": "CURRENT_FAIL"}
    return {"status": "CURRENT_UNKNOWN", "receipt_outcome": outcome}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("verify", "assert-current"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--policy", type=Path, required=True)
        cmd.add_argument("--workspace", type=Path, required=True)
        cmd.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.action == "verify":
        result = verify(args.policy, args.workspace, args.receipt)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["outcome"] == "PASS" else 1
    result = assert_current(args.policy, args.workspace, args.receipt)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "CURRENT_PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
