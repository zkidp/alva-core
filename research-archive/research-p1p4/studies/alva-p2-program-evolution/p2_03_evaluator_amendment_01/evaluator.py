"""Total bounded host-contract evaluator for P2-03 valid workspaces.

Task-produced absence is a structured rule failure. Contract corruption,
confinement violations, unavailable project roots, hash mismatch, and verifier
execution failures remain infrastructure incidents.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path


class EvaluatorInfrastructureError(RuntimeError):
    pass


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run(command):
    started = time.monotonic()
    try:
        completed = subprocess.run([str(x) for x in command], text=True,
            encoding="utf-8", errors="replace", stdout=subprocess.PIPE,
            stderr=subprocess.PIPE)
    except OSError as exc:
        raise EvaluatorInfrastructureError("VERIFIER_EXECUTABLE_UNAVAILABLE") from exc
    return {"exit_code": completed.returncode, "stdout": completed.stdout,
            "stderr": completed.stderr, "wall_seconds": time.monotonic() - started}


def load_contract(path: Path, expected_sha256: str):
    path = Path(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise EvaluatorInfrastructureError("EVALUATOR_SPEC_UNAVAILABLE") from exc
    if sha256(raw) != expected_sha256:
        raise EvaluatorInfrastructureError("EVALUATOR_HASH_MISMATCH")
    try:
        contract = json.loads(raw)
    except (UnicodeError, ValueError) as exc:
        raise EvaluatorInfrastructureError("MALFORMED_EVALUATOR_CONTRACT") from exc
    if not isinstance(contract, dict) or contract.get("evaluator") != "host_contract_v1":
        raise EvaluatorInfrastructureError("MALFORMED_EVALUATOR_CONTRACT")
    rules = contract.get("rules")
    if not isinstance(rules, list):
        raise EvaluatorInfrastructureError("MALFORMED_EVALUATOR_CONTRACT")
    for rule in rules:
        if (not isinstance(rule, dict) or set(rule) != {"file", "kind", "value"}
                or rule["kind"] not in ("contains", "not_contains")
                or not isinstance(rule["file"], str)
                or not isinstance(rule["value"], str)):
            raise EvaluatorInfrastructureError("MALFORMED_EVALUATOR_CONTRACT")
    return contract


def confined(root: Path, relative: str) -> Path:
    if not relative or "\x00" in relative:
        raise EvaluatorInfrastructureError("EVALUATOR_PATH_CONFINEMENT_VIOLATION")
    candidate = (root / relative).resolve()
    if candidate != root and root not in candidate.parents:
        raise EvaluatorInfrastructureError("EVALUATOR_PATH_CONFINEMENT_VIOLATION")
    return candidate


def evaluate(binary: Path, project_root: Path, contract_path: Path,
             expected_contract_sha256: str, build_parent: Path | None = None):
    binary, root = Path(binary).resolve(), Path(project_root).resolve()
    if not root.is_dir() or not (root / "alva.toml").is_file():
        raise EvaluatorInfrastructureError("AUTHORITATIVE_PROJECT_ROOT_UNAVAILABLE")
    if not binary.is_file():
        raise EvaluatorInfrastructureError("VERIFIER_EXECUTABLE_UNAVAILABLE")
    contract = load_contract(contract_path, expected_contract_sha256)
    check = run([binary, "project", "check", root / "alva.toml", "--json"])
    if build_parent is None:
        temporary = tempfile.TemporaryDirectory(prefix="alva-p2-03-eval-")
        build_root = Path(temporary.name) / "test"
    else:
        temporary = None
        build_root = Path(build_parent) / "test"
    try:
        tests = run([binary, "project", "build", root / "alva.toml",
                     "--test", "--out-dir", build_root])
    finally:
        if temporary is not None:
            temporary.cleanup()
    rows = []
    for ordinal, rule in enumerate(contract["rules"], 1):
        path = confined(root, rule["file"])
        try:
            text = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            rows.append({**rule, "ordinal": ordinal, "passed": False,
                         "reason": "MISSING_REQUIRED_SOURCE_PATH"})
            continue
        except (OSError, UnicodeError) as exc:
            raise EvaluatorInfrastructureError("EVALUATOR_SOURCE_IO_FAILURE") from exc
        predicate = rule["value"] in text
        passed = predicate if rule["kind"] == "contains" else not predicate
        rows.append({**rule, "ordinal": ordinal, "passed": passed,
                     "reason": "RULE_SATISFIED" if passed else "TASK_STATE_DOES_NOT_SATISFY_RULE"})
    joint = check["exit_code"] == 0 and tests["exit_code"] == 0 and all(
        row["passed"] for row in rows)
    return {"compiler": check, "compiler_pass": check["exit_code"] == 0,
            "host_contract_pass": all(row["passed"] for row in rows),
            "joint_correctness": joint, "public_tests": tests,
            "public_tests_pass": tests["exit_code"] == 0, "rules": rows,
            "status": "PASS" if joint else "FAIL",
            "failure_class": None if joint else "ORDINARY_TASK_FAIL"}

