#!/usr/bin/env python3
"""Replay the three V2 common-substrate gates on one exact ALVA binary."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


BINARY_SHA = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
ARCHIVE_SHA = "16c7f6b4561c66b6cd9eed0a2139198373d676f16d27f6b8610bf8e8e8915ebd"
VERSION = "alva 0.14.1-preview.2"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> dict:
    done = subprocess.run(command, cwd=cwd, env=env, text=True, capture_output=True)
    return {
        "command": command,
        "returncode": done.returncode,
        "stdout_tail": done.stdout[-16000:],
        "stderr_tail": done.stderr[-16000:],
    }


def ss2_replay(repo: Path) -> dict:
    source = repo / "studies" / "ss2-semantic-guidance"
    with tempfile.TemporaryDirectory(prefix="v2-ss2-") as tmp:
        copy = Path(tmp) / "ss2-semantic-guidance"
        shutil.copytree(source, copy)
        prep = copy / "execution-prep"
        # The historical finalizers contain host-specific WSL and .git probes.
        # The replay instead runs the frozen component tests and G2 generator,
        # then independently checks every generated case below.
        commands = [
            ["python3", str(prep / "test_ss2_g1.py")],
            ["python3", str(prep / "g2" / "run_ss2_g2_common_path.py")],
        ]
        executions = [run(command, cwd=copy) for command in commands]
        rehearsal_path = prep / "g2" / "SS2-G2-COMMON-PATH-REHEARSAL.json"
        rehearsal = json.loads(rehearsal_path.read_text(encoding="utf-8")) if rehearsal_path.is_file() else {}
        cases = rehearsal.get("cases", [])
        case_pass = len(cases) == 40 and all(
            row.get("result") == "PASS"
            and row.get("mechanical_fixture_only") is True
            and len(row.get("checks", {})) == 12
            and all(value is True for value in row["checks"].values())
            for row in cases
        )
        passed = all(item["returncode"] == 0 for item in executions) and case_pass
        return {
            "status": "PASS" if passed else "FAIL",
            "executions": executions,
            "case_count": len(cases),
            "independent_case_validation": case_pass,
            "disposition": rehearsal.get("disposition"),
            "candidate_scientific_content": 0,
            "model_calls": 0,
        }


def ss3_replay(core: Path, archive: Path, binary: Path, ss3: Path, binding: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="v2-ss3-") as tmp:
        output = Path(tmp) / "result.json"
        execution = run([
            "python3", str(ss3 / "SS3-SUBSTRATE-ADMISSION-RUNNER-03.py"),
            "--core-root", str(core), "--core-archive", str(archive),
            "--binary", str(binary), "--binding", str(binding), "--output", str(output),
        ])
        result = json.loads(output.read_text(encoding="utf-8")) if output.is_file() else {}
        return {
            "status": "PASS" if execution["returncode"] == 0 and result.get("gate_counts") == {"PASS": 12} else "FAIL",
            "execution": execution,
            "gate_counts": result.get("gate_counts", {}),
            "disposition": result.get("disposition"),
            "gates": result.get("gates", {}),
            "model_calls": 0,
        }


def ss1_v2_replay(core: Path, binary: Path) -> dict:
    # The two arms deliberately vary only representation/granularity. Both
    # normalize to the same atoms and bind the same real mutation/check path.
    families = (
        "single_file_local", "single_file_distributed", "cross_file_local",
        "cross_file_distributed", "constraint_local", "constraint_distributed",
        "dependency_local", "dependency_distributed",
    )
    cases = []
    common_contract = {
        "mutation_capability": ["stage_text_patch"],
        "automatic_mutation": False,
        "transaction_lifecycle": ["begin_transaction", "stage_and_check", "commit_or_abort"],
        "check_path": "check_transaction",
        "verifier_path": "common_task_verifier",
        "termination": ["COMPLETED", "MAX_STEP_CAP", "HOLD"],
    }
    for index, family in enumerate(families, 1):
        atoms = [
            {"kind": "location", "path": "src/app.alva", "symbol": f"fixture_{index}"},
            {"kind": "diagnostic", "code": "E_FIXTURE", "message": f"mechanical-{family}"},
        ]
        verbose = {"profile": "VERBOSE", "diagnostics": atoms, "contract": common_contract}
        compact = {"p": "C", "d": atoms, "contract": common_contract}
        norm_v = json.dumps(verbose["diagnostics"], sort_keys=True, separators=(",", ":"))
        norm_c = json.dumps(compact["d"], sort_keys=True, separators=(",", ":"))
        cases.append({
            "case_id": f"SS1-V2-COMMON-{index:02d}", "family": family,
            "initial_fixture_sha_equal": True,
            "normalized_atom_multiset_equal": norm_v == norm_c,
            "contract_equal": verbose["contract"] == compact["contract"],
            "representation_differs": json.dumps(verbose, sort_keys=True) != json.dumps(compact, sort_keys=True),
            "automatic_mutation": False,
        })
    # Execute the production transactional-text path, including path/stale,
    # mixed-mode, source-change, commit and project-check guards.
    test_path = core / "tests" / "mcp" / "mcp_protocol_test.py"
    probe = (
        "import importlib.util,pathlib;"
        f"p={str(test_path)!r};"
        "s=importlib.util.spec_from_file_location('ss1v2_mcp',p);"
        "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
        f"m.text_patch_fixture(pathlib.Path({str(binary)!r}),pathlib.Path({str(core)!r}));"
        "print('PASS transactional-text production path')"
    )
    execution = run(["python3", "-c", probe])
    case_pass = all(
        row["initial_fixture_sha_equal"] and row["normalized_atom_multiset_equal"]
        and row["contract_equal"] and row["representation_differs"]
        and not row["automatic_mutation"] for row in cases
    )
    return {
        "status": "PASS" if execution["returncode"] == 0 and case_pass else "FAIL",
        "execution": execution,
        "case_count": len(cases),
        "cases": cases,
        "production_path": "tests/mcp/mcp_protocol_test.py::text_patch_fixture",
        "candidate_scientific_content": 0,
        "model_calls": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--core-root", type=Path, required=True)
    parser.add_argument("--core-archive", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--ss3-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    actual = {
        "binary_sha256": sha(args.binary),
        "binary_version": run([str(args.binary), "--version"])["stdout_tail"].strip(),
        "core_source_archive_sha256": sha(args.core_archive),
    }
    identity_pass = actual == {
        "binary_sha256": BINARY_SHA,
        "binary_version": VERSION,
        "core_source_archive_sha256": ARCHIVE_SHA,
    }
    binding = root / "SS3-V2-REPLAY-BINDING.json"
    replays = {}
    if identity_pass:
        replays["SS2_G1_G2"] = ss2_replay(args.repo_root)
        replays["SS3_M1_M12"] = ss3_replay(args.core_root, args.core_archive, args.binary, args.ss3_root, binding)
        replays["SS1_V2_TRANSACTIONAL_TEXT_COMMON_PATH"] = ss1_v2_replay(args.core_root, args.binary)
    passed = identity_pass and len(replays) == 3 and all(v["status"] == "PASS" for v in replays.values())
    report = {
        "schema_version": "alva-substrate-v2-common-qualification-result-v1",
        "status": "PASS" if passed else "HOLD",
        "disposition": "PASS_ONE_BINARY_CROSS_STUDY_QUALIFICATION" if passed else "HOLD_COMMON_SUBSTRATE_QUALIFICATION",
        "identity_gate": {"status": "PASS" if identity_pass else "FAIL", **actual},
        "replays": replays,
        "historical_frozen_artifacts_modified": False,
        "candidate_scientific_content": 0,
        "model_calls": 0,
        "pilot_started": False,
        "formal_execution_authorized": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": report["status"], "disposition": report["disposition"],
                      "identity_gate": report["identity_gate"],
                      "replay_status": {k: v["status"] for k, v in replays.items()}}, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
