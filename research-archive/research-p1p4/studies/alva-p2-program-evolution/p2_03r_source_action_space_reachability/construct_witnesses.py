#!/usr/bin/env python3
"""Construct zero-model reachability witnesses through the operative Host."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import tempfile
from pathlib import Path


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def files(root: Path) -> dict[str, Path]:
    return {path.relative_to(root).as_posix(): path for path in root.rglob("*") if path.is_file()}


parser = argparse.ArgumentParser()
parser.add_argument("--research", required=True, type=Path)
parser.add_argument("--runner", required=True, type=Path)
parser.add_argument("--binary", required=True, type=Path)
parser.add_argument("--requirements-output", required=True, type=Path)
parser.add_argument("--witness-output", required=True, type=Path)
args = parser.parse_args()
research, runner, binary = args.research.resolve(), args.runner.resolve(), args.binary.resolve()
host_module = load_module(runner, "p2_03_witness_host")
study = research / "studies/alva-p2-program-evolution"
amendment = study / "p2_03_evaluator_amendment_01/evaluator.py"
evaluator = load_module(amendment, "p2_03_total_evaluator")
starts = {row["transition"]: row for row in json.loads((study / "p2_03_execution_freeze_01/state_construction/source-start-manifest.json").read_text(encoding="utf-8"))["records"]}
verifiers = {row["transition"]: row for row in json.loads((study / "p2_03_execution_freeze_01/state_construction/final-verifier-manifest.json").read_text(encoding="utf-8"))["records"]}

requirements, witnesses = [], []
with tempfile.TemporaryDirectory(prefix="alva-p2-03r-witness-") as temporary:
    temp = Path(temporary)
    for project, prefix in (("store_split", "STORE"), ("build_system", "BUILD")):
        for index in range(8):
            transition = f"{prefix}-E{index + 1:02d}"
            predecessor = study / f"freeze/chains/{project}/P{index}"
            reference = study / f"freeze/chains/{project}/P{index + 1}"
            before, after = files(predecessor), files(reference)
            changed = []
            for relative in sorted(set(before) | set(after)):
                before_sha = digest(before[relative].read_bytes()) if relative in before else None
                after_sha = digest(after[relative].read_bytes()) if relative in after else None
                if before_sha != after_sha:
                    changed.append({"path": relative, "before_sha256": before_sha, "after_sha256": after_sha})
            added = [row["path"] for row in changed if row["before_sha256"] is None]
            deleted = [row["path"] for row in changed if row["after_sha256"] is None]
            classifications = []
            if added: classifications.append("NEW_FILE_REQUIRED")
            if deleted: classifications.append("FILE_DELETE_REQUIRED")
            if "alva.toml" in [row["path"] for row in changed]: classifications.append("MANIFEST_CHANGE_REQUIRED")
            if len(changed) > 1: classifications.append("MULTI_FILE_CHANGE")
            if not added and not deleted: classifications.append("EXISTING_FILE_EDIT_ONLY")
            rename_pairs = []
            for deleted_row in (row for row in changed if row["after_sha256"] is None):
                for added_row in (row for row in changed if row["before_sha256"] is None):
                    if deleted_row["before_sha256"] == added_row["after_sha256"]:
                        rename_pairs.append({"from": deleted_row["path"], "to": added_row["path"]})
            if rename_pairs: classifications.append("FILE_RENAME_REQUIRED")
            requirements.append({"transition": transition, "project": project,
                "predecessor": f"P{index}", "reference": f"P{index + 1}",
                "changed_files": changed, "classifications": classifications,
                "new_files": added, "deleted_files": deleted, "rename_pairs": rename_pairs})

            workspace = temp / transition / "workspace"
            shutil.copytree(predecessor, workspace)
            start_hash = host_module.full_tree_hash(workspace)
            expected_start = starts[transition]["tree_sha256"]
            host = host_module.Host(binary, workspace, transition,
                {"through_predecessor": f"{prefix}-P{index}"}, {"obligations": []},
                temp / transition / "tool-build", {"wall_seconds": 1200, "tool_calls": 160})
            operations = []
            expressible = True
            ordered = sorted(changed, key=lambda row: (row["path"] == "alva.toml", row["path"]))
            for row in ordered:
                path = row["path"]
                if row["after_sha256"] is None or not (path.endswith(".alva") or path == "alva.toml"):
                    expressible = False
                    operations.append({"tool": "exact_source_edit", "path": path,
                        "status": "UNEXPRESSIBLE_REQUIRED_CHANGE"})
                    continue
                old_text = before[path].read_text(encoding="utf-8") if path in before else ""
                new_text = after[path].read_text(encoding="utf-8")
                revision = host_module.full_tree_hash(workspace)
                result, conflict = host.dispatch("exact_source_edit", {"path": path,
                    "old_text": old_text, "new_text": new_text,
                    "expected_source_revision_sha256": revision})
                operations.append({"tool": "exact_source_edit", "path": path,
                    "expected_source_revision_sha256": revision,
                    "old_text_source": f"frozen:{project}/P{index}/{path}" if path in before else "EMPTY_CREATE_SENTINEL",
                    "old_text_sha256": digest(old_text.encode()),
                    "new_text_source": f"frozen:{project}/P{index + 1}/{path}",
                    "new_text_sha256": digest(new_text.encode()),
                    "accepted": result.get("ok") is True, "conflict": conflict,
                    "result_source_revision_sha256": result.get("source_revision_sha256"),
                    "error_code": result.get("error_code")})
                expressible &= result.get("ok") is True and not conflict
            check, check_conflict = host.dispatch("project_check", {})
            operations.append({"tool": "project_check", "accepted": check.get("ok") is True,
                "conflict": check_conflict, "exit_code": check.get("check", {}).get("exit_code")})
            test, test_conflict = host.dispatch("project_test", {})
            operations.append({"tool": "project_test", "accepted": test.get("ok") is True,
                "conflict": test_conflict, "exit_code": test.get("test", {}).get("exit_code")})
            ready, ready_conflict = host.dispatch("continue_transition",
                {"status": "READY_FOR_FINAL_VERIFICATION", "summary": "zero-model reachability witness"})
            operations.append({"tool": "continue_transition", "accepted": ready.get("ok") is True,
                "conflict": ready_conflict, "status": ready.get("status")})
            verifier = verifiers[transition]
            verification = evaluator.evaluate(binary, workspace,
                study / verifier["evaluator_path"], verifier["evaluator_sha256"],
                temp / transition / "final-evaluator")
            final_hash = host_module.full_tree_hash(workspace)
            reference_hash = host_module.full_tree_hash(reference)
            reachable = (start_hash == expected_start and expressible and
                check.get("ok") is True and test.get("ok") is True and
                verification["joint_correctness"])
            witnesses.append({"transition": transition, "project": project,
                "status": "REACHABLE" if reachable else "UNREACHABLE_TOOL_SURFACE",
                "start_tree_sha256": start_hash, "expected_start_tree_sha256": expected_start,
                "start_state_exact": start_hash == expected_start,
                "operations": operations, "state_changes_only_through_operative_tools": True,
                "compiler_check_pass": check.get("ok") is True,
                "public_test_pass": test.get("ok") is True,
                "host_evaluator_pass": verification["host_contract_pass"],
                "joint_correctness": verification["joint_correctness"],
                "final_tree_sha256": final_hash, "reference_tree_sha256": reference_hash,
                "final_byte_equal_reference": final_hash == reference_hash,
                "missing_capability": None if reachable else "REQUIRED_CHANGE_NOT_EXPRESSIBLE_OR_VERIFIER_FAILED"})

requirements_output = {"schema": "alva-p2-03r-transition-requirements-v1",
    "transitions": requirements,
    "summary": {"transitions": 16,
        "introduction_steps": sum(bool(row["new_files"]) for row in requirements),
        "new_files": sum(len(row["new_files"]) for row in requirements),
        "deletion_steps": sum(bool(row["deleted_files"]) for row in requirements),
        "rename_steps": sum(bool(row["rename_pairs"]) for row in requirements)},
    "model_calls_executed": 0}
witness_output = {"schema": "alva-p2-03r-witness-results-v1",
    "witnesses": witnesses,
    "summary": {"reachable": sum(row["status"] == "REACHABLE" for row in witnesses),
        "unreachable_tool_surface": sum(row["status"] == "UNREACHABLE_TOOL_SURFACE" for row in witnesses),
        "hold_audit_implementation_defect": 0},
    "model_calls_executed": 0, "provider_requests": 0}
for path, value in ((args.requirements_output, requirements_output), (args.witness_output, witness_output)):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical(value))
print(json.dumps({"status": "PASS" if witness_output["summary"]["reachable"] == 16 else "FAIL",
    **witness_output["summary"], "model_calls": 0}, sort_keys=True))
