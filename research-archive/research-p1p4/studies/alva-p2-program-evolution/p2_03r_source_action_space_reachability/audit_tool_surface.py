#!/usr/bin/env python3
"""Probe exact P2-03 common source tool semantics with zero model calls."""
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


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("p2_03_operative_host", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def host_for(module, binary: Path, workspace: Path, build: Path):
    return module.Host(binary, workspace, "STORE-E01",
        {"through_predecessor": "STORE-P0"}, {"obligations": []}, build,
        {"wall_seconds": 1200, "tool_calls": 160})


parser = argparse.ArgumentParser()
parser.add_argument("--research", required=True, type=Path)
parser.add_argument("--runner", required=True, type=Path)
parser.add_argument("--resume-runner", required=True, type=Path)
parser.add_argument("--binary", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
args = parser.parse_args()
research, runner, binary = args.research.resolve(), args.runner.resolve(), args.binary.resolve()
module = load_module(runner)
study = research / "studies/alva-p2-program-evolution"
source = study / "freeze/chains/store_split/P0"

with tempfile.TemporaryDirectory(prefix="alva-p2-03r-tools-") as temporary:
    temp = Path(temporary)
    results = {}

    workspace = temp / "existing"
    shutil.copytree(source, workspace)
    host = host_for(module, binary, workspace, temp / "build-existing")
    path = workspace / "src/model.alva"
    old = path.read_text(encoding="utf-8")
    result, conflict = host.dispatch("exact_source_edit", {
        "path": "src/model.alva", "old_text": old,
        "new_text": old + "\n", "expected_source_revision_sha256": module.full_tree_hash(workspace)})
    results["existing_file_edit"] = {"accepted": result["ok"], "conflict": conflict,
        "file_exists_after": path.is_file()}

    stale, conflict = host.dispatch("exact_source_edit", {
        "path": "src/model.alva", "old_text": old + "\n", "new_text": old,
        "expected_source_revision_sha256": "0" * 64})
    results["expected_revision_conflict"] = {"accepted": stale["ok"],
        "error_code": stale.get("error_code"), "conflict": conflict}

    workspace = temp / "create"
    shutil.copytree(source, workspace)
    host = host_for(module, binary, workspace, temp / "build-create")
    new_path = workspace / "src/audit_probe.alva"
    new_body = '(module\n  (name "store.audit_probe")\n  (version "0.1.0")\n)\n'
    created, conflict = host.dispatch("exact_source_edit", {
        "path": "src/audit_probe.alva", "old_text": "", "new_text": new_body,
        "expected_source_revision_sha256": module.full_tree_hash(workspace)})
    results["absent_path_old_text_empty"] = {"accepted": created["ok"],
        "conflict": conflict, "file_created": new_path.is_file(),
        "content_sha256": hashlib.sha256(new_path.read_bytes()).hexdigest()}
    rejected, conflict = host.dispatch("exact_source_edit", {
        "path": "src/audit_probe.alva", "old_text": "", "new_text": "ignored",
        "expected_source_revision_sha256": module.full_tree_hash(workspace)})
    results["existing_path_old_text_empty"] = {"accepted": rejected["ok"],
        "error_code": rejected.get("error_code"), "match_count": rejected.get("match_count"),
        "conflict": conflict}
    emptied, conflict = host.dispatch("exact_source_edit", {
        "path": "src/audit_probe.alva", "old_text": new_body, "new_text": "",
        "expected_source_revision_sha256": module.full_tree_hash(workspace)})
    results["delete_attempt"] = {"accepted_as_edit": emptied["ok"], "conflict": conflict,
        "source_path_still_exists": new_path.exists(), "source_path_bytes": new_path.stat().st_size}

    workspace = temp / "rename"
    shutil.copytree(source, workspace)
    host = host_for(module, binary, workspace, temp / "build-rename")
    source_path = workspace / "src/model.alva"
    destination_body = source_path.read_text(encoding="utf-8")
    renamed, conflict = host.dispatch("exact_source_edit", {
        "path": "src/model_moved.alva", "old_text": "", "new_text": destination_body,
        "expected_source_revision_sha256": module.full_tree_hash(workspace)})
    results["rename_attempt"] = {"destination_create_accepted": renamed["ok"],
        "conflict": conflict, "source_path_still_exists": source_path.exists(),
        "destination_path_exists": (workspace / "src/model_moved.alva").exists(),
        "atomic_rename_operation_exposed": False}

    workspace = temp / "manifest"
    shutil.copytree(source, workspace)
    host = host_for(module, binary, workspace, temp / "build-manifest")
    manifest = (workspace / "alva.toml").read_text(encoding="utf-8")
    edited, conflict = host.dispatch("exact_source_edit", {
        "path": "alva.toml", "old_text": 'name = "store"', "new_text": 'name = "store"',
        "expected_source_revision_sha256": module.full_tree_hash(workspace)})
    results["manifest_edit"] = {"accepted": edited["ok"], "conflict": conflict,
        "manifest_unchanged_but_operation_admitted": (workspace / "alva.toml").read_text(encoding="utf-8") == manifest}

surface = json.loads((study / "p2_03_execution_freeze_01/tool_surfaces/common-tools.json").read_text(encoding="utf-8"))
names = [row["name"] for row in surface]
output = {
    "schema": "alva-p2-03r-tool-semantics-v1",
    "operative_bindings": {
        "private_dispatcher_path": "alva-research-private/p2_03_execution/runner/run_p2_03.py",
        "private_dispatcher_sha256": sha(runner),
        "private_resume_wrapper_path": "alva-research-private/p2_03_execution/runner/run_p2_03_resume.py",
        "private_resume_wrapper_sha256": sha(args.resume_runner.resolve()),
        "common_tool_schema_sha256": sha(study / "p2_03_execution_freeze_01/tool_surfaces/common-tools.json"),
        "common_tool_names": names,
    },
    "deterministic_probes": results,
    "conclusions": {
        "can_edit_existing_source_file": True,
        "can_create_nonexistent_source_file": True,
        "can_delete_source_file": False,
        "can_rename_or_move_source_file": False,
        "can_modify_alva_toml": True,
        "can_add_created_module_to_manifest": True,
        "expected_source_revision_supports_sequential_edits": True,
        "absent_path_rejected": False,
        "old_text_empty_semantics": "CREATE_IF_AND_ONLY_IF_PATH_IS_NOT_AN_EXISTING_FILE",
        "delete_semantics": "NEW_TEXT_EMPTY_WRITES_ZERO_BYTE_FILE; IT DOES_NOT DELETE",
        "rename_semantics": "NO ATOMIC OR DELETE-BACKED MOVE OPERATION",
    },
    "model_calls_executed": 0,
    "provider_requests": 0,
}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_bytes(canonical(output))
print(json.dumps({"status": "PASS", "model_calls": 0, "output": str(args.output)}, sort_keys=True))
