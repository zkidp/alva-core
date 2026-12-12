#!/usr/bin/env python3
"""P0: qualification candidate-package interface loader (amendment 02).

Maps the real directory-based Author-B package (CANDIDATE-ARTIFACT-MANIFEST)
to the frozen seven-field qualification contract. Mechanical and fail-closed.
No gate scientific meaning is changed.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
from pathlib import Path
from typing import Any


class PackageInterfaceError(RuntimeError):
    pass


HOLD = "HOLD_E5_CANDIDATE_PACKAGE_INTERFACE"


def to_wsl_path(path: Path) -> str:
    """Convert a Windows absolute path to a WSL path (/mnt/c/...)."""
    resolved = str(path.resolve())
    match = re.match(r"^([A-Za-z]):\\(.*)$", resolved)
    if match:
        drive = match.group(1).lower()
        rest = match.group(2).replace("\\", "/")
        return f"/mnt/{drive}/{rest}"
    return resolved.replace("\\", "/")


def _require(cond: bool, message: str) -> None:
    if not cond:
        raise PackageInterfaceError(f"{HOLD}: {message}")


def load_manifest(candidate_dir: Path) -> dict[str, Any]:
    path = candidate_dir / "CANDIDATE-ARTIFACT-MANIFEST.json"
    _require(path.is_file(), "CANDIDATE-ARTIFACT-MANIFEST.json missing")
    payload = json.loads(path.read_text(encoding="utf-8"))
    _require(isinstance(payload, dict), "manifest is not a JSON object")
    return payload


def derive_binding(manifest: dict[str, Any]) -> dict[str, Any]:
    """Derive the frozen seven-field contract from the real manifest."""
    candidate_id = manifest.get("candidate_id")
    _require(isinstance(candidate_id, str) and candidate_id, "candidate_id missing")

    verifier = manifest.get("verifier", {})
    template = verifier.get("command_template")
    _require(isinstance(template, str) and template, "verifier.command_template missing")

    inventory = manifest.get("artifact_inventory")
    _require(isinstance(inventory, list) and inventory, "artifact_inventory empty/missing")
    required_files: list[str] = []
    artifact_hashes: dict[str, str] = {}
    for entry in inventory:
        path = entry.get("path")
        sha = entry.get("sha256")
        _require(isinstance(path, str) and path, "inventory entry missing path")
        _require(isinstance(sha, str) and sha, f"inventory entry missing sha256 for {path}")
        # Exclude the manifest's own self-entry: its hash cannot be
        # self-referential and is bound externally by the stage freeze /
        # role bundle. (Amendment 02; do not manufacture a self-hash.)
        if path == "CANDIDATE-ARTIFACT-MANIFEST.json" and sha.startswith("self:"):
            continue
        required_files.append(path)
        artifact_hashes[path] = sha
    _require(len(set(required_files)) == len(required_files), "duplicate inventory paths")

    evidence = manifest.get("evidence_files")
    _require(isinstance(evidence, list), "evidence_files missing")
    evidence_paths: list[str] = []
    for entry in evidence:
        if isinstance(entry, str):
            evidence_paths.append(entry)
        elif isinstance(entry, dict) and isinstance(entry.get("path"), str):
            evidence_paths.append(entry["path"])
        else:
            raise PackageInterfaceError(
                f"{HOLD}: evidence_files entry must be a path string or {{path: ...}}"
            )
    authored = list(dict.fromkeys([*required_files, *evidence_paths]))

    variants = manifest.get("wrong_variants")
    _require(isinstance(variants, list) and len(variants) == 2,
             "wrong_variants must be exactly 2")
    wrong_variant_dirs: list[str] = []
    wrong_variant_tree_hashes: dict[str, str] = {}
    for v in variants:
        vpath = v.get("path")
        vtree = v.get("tree_sha256")
        _require(isinstance(vpath, str) and vpath, "wrong variant missing path")
        _require(isinstance(vtree, str) and vtree, f"wrong variant missing tree_sha256 for {vpath}")
        wrong_variant_dirs.append(vpath)
        wrong_variant_tree_hashes[vpath] = vtree

    return {
        "candidate_id": candidate_id,
        "verifier_command": template,
        "authored_artifacts": authored,
        "required_files": required_files,
        "artifact_hashes": artifact_hashes,
        "wrong_variant_dirs": wrong_variant_dirs,
        "wrong_variant_tree_hashes": wrong_variant_tree_hashes,
    }


def resolve_verifier_command(
    template: str,
    candidate_root: Path,
    workspace: Path,
    *,
    wsl: bool = True,
    include_workspace: bool = True,
) -> list[str]:
    """Substitute <candidate_root> and <workspace_directory> then split."""
    root_arg = to_wsl_path(candidate_root) if wsl else str(candidate_root)
    ws_arg = to_wsl_path(workspace) if wsl else str(workspace)
    cmd = template.replace("<candidate_root>", root_arg)
    if include_workspace:
        cmd = cmd.replace("<workspace_directory>", ws_arg)
    else:
        cmd = cmd.replace(" <workspace_directory>", "")
        cmd = cmd.replace("<workspace_directory>", "")
    parts = cmd.split()
    _require(bool(parts), "verifier command empty after substitution")
    if wsl:
        # Run inside WSL with an explicit cd to the workspace. The {WORKSPACE}
        # placeholder is replaced by the gate checker with the WSL path of the
        # clean/variant workspace at each run. Windows cwd stays a safe path.
        if "<workspace_directory>" in " ".join(parts):
            inner = " ".join(shlex.quote(p) for p in parts).replace(
                "<workspace_directory>", "{WORKSPACE}"
            )
        else:
            inner = " ".join(shlex.quote(p) for p in parts) + " {WORKSPACE}"
        return ["wsl", "bash", "-lc", "cd {WORKSPACE} && " + inner]
    return parts


def fixture_text(candidate_dir: Path) -> str:
    fixture_root = candidate_dir / "fixture"
    _require(fixture_root.is_dir(), "fixture/ directory missing")
    chunks = []
    for path in sorted(fixture_root.rglob("*")):
        if path.is_file():
            chunks.append(path.read_text(encoding="utf-8"))
    _require(bool(chunks), "fixture/ has no files")
    return "\n".join(chunks)


def canonical_text_workspace(manifest: dict[str, Any]) -> str:
    refs = manifest.get("reference_workspaces", {})
    text = refs.get("canonical_text", {})
    path = text.get("path")
    _require(isinstance(path, str) and path, "reference_workspaces.canonical_text.path missing")
    return path


def wrong_variant_workspaces(manifest: dict[str, Any]) -> list[str]:
    variants = manifest.get("wrong_variants")
    _require(isinstance(variants, list) and len(variants) == 2,
             "wrong_variants must be exactly 2")
    return [v.get("path") for v in variants]


def dry_validate(
    candidate_dir: Path,
) -> dict[str, Any]:
    """Mechanical dry validation of the interface only (no gate verdict)."""
    manifest = load_manifest(candidate_dir)
    binding = derive_binding(manifest)
    text = fixture_text(candidate_dir)
    canon = canonical_text_workspace(manifest)
    _require((candidate_dir / canon).is_dir(), f"canonical text workspace missing: {canon}")
    variants = wrong_variant_workspaces(manifest)
    for v in variants:
        _require((candidate_dir / v).is_dir(), f"wrong-variant workspace missing: {v}")
    cmd = resolve_verifier_command(
        binding["verifier_command"], candidate_dir, candidate_dir / canon
    )
    return {
        "status": "INTERFACE_VALID",
        "candidate_id": binding["candidate_id"],
        "derived_required_files": len(binding["required_files"]),
        "derived_authored_artifacts": len(binding["authored_artifacts"]),
        "derived_wrong_variant_dirs": binding["wrong_variant_dirs"],
        "fixture_text_chars": len(text),
        "canonical_text_workspace": canon,
        "resolved_verifier_command": cmd,
    }


def _run_verifier_identity(
    verifier_command: Sequence[str], workspace: Path
) -> dict[str, Any]:
    import hashlib
    proc = subprocess.run(
        list(verifier_command),
        cwd=str(workspace),
        capture_output=True,
        text=True,
    )
    identity = hashlib.sha256(
        f"{proc.returncode}\n{proc.stdout}\n{proc.stderr}".encode("utf-8")
    ).hexdigest()
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "identity": identity,
    }


def full_dry_validate(candidate_dir: Path) -> dict[str, Any]:
    """Amendment 02 §6: mechanical interface + REAL I6/I8 execution."""
    import tempfile
    import shutil
    import e5_gate_checkers as gates

    manifest = load_manifest(candidate_dir)
    binding = derive_binding(manifest)
    canon_rel = canonical_text_workspace(manifest)
    canon_ws = candidate_dir / canon_rel
    verifier_command = resolve_verifier_command(
        binding["verifier_command"], candidate_dir, canon_ws,
        include_workspace=False,
    )

    # I6: 3 clean runs against canonical TEXT workspace
    i6 = gates.i6_verifier_determinism(
        verifier_command, canon_ws, workspace_arg=to_wsl_path
    )

    # I8: both complete variant workspaces
    variants = [candidate_dir / v for v in wrong_variant_workspaces(manifest)]
    i8 = gates.i8_targeted_wrong_variants_fail(
        verifier_command,
        variants,
        binding["wrong_variant_tree_hashes"],
        workspace_arg=to_wsl_path,
    )

    return {
        "candidate_id": binding["candidate_id"],
        "interface": dry_validate(candidate_dir),
        "i6": i6,
        "i8": i8,
    }


if __name__ == "__main__":
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-dir", type=Path, required=True)
    parser.add_argument("--full", action="store_true",
                        help="run real I6/I8 execution (amendment 02 §6)")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = (
            full_dry_validate(args.candidate_dir)
            if args.full else dry_validate(args.candidate_dir)
        )
    except PackageInterfaceError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)
    if args.output:
        args.output.write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
