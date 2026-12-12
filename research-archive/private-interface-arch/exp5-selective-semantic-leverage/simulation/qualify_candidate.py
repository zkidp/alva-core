#!/usr/bin/env python3
"""E5 formal qualification entry point (P0-39/40/41).

The single normative path to QUALIFIED/UNQUALIFIED. All inputs are loaded
mechanically from frozen bytes; verdict requires exact G1-G8 (Reviewer C) and
I1-I8 (mechanical) all PASS; no operator supplies verifier command or artifact
selection.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

import e5_gate_checkers as gates
import qualify_loader_am02 as loader


GATE_IDS = ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8")
MECHANICAL_GATE_IDS = ("I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8")
CANDIDATE_ID_RE = re.compile(r"C\d{3}")
CANDIDATE_SLOT_RANGE_RE = re.compile(r"(C\d{3})-(C\d{3})")
IDENTIFIER_LITERAL_TOKENS = frozenset({"true", "false"})
CORPUS_BINDING_REQUIRED_KEYS = (
    "path",
    "canonical_commit",
    "git_blob_object_id",
    "canonical_raw_sha256",
    "historical_host_crlf_sha256",
    "classification",
    "normative_i4_bytes",
)


class QualificationError(RuntimeError):
    pass


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _copy_workspace(src: Path, dst: Path) -> None:
    for item in src.iterdir():
        if item.is_file():
            shutil.copy2(item, dst / item.name)
        elif item.is_dir():
            shutil.copytree(item, dst / item.name)


def _derive_load_bearing_identifiers(statement_text: str) -> list[str]:
    """Amendment 03: explicit structural tokens only.

    Load-bearing identifiers are the backtick-delimited code identifiers
    named in the authoritative statement. Obligation-span prose words are NOT
    identifiers, and true/false literals are excluded from derivation.
    """
    tokens = re.findall(r"`([A-Za-z_][A-Za-z0-9_]*)`", statement_text)
    return sorted(
        token for token in tokens if token.lower() not in IDENTIFIER_LITERAL_TOKENS
    )


def _corpus_binding_valid(binding: dict[str, Any]) -> tuple[bool, str]:
    """Fail-closed schema check for the frozen corpus identity binding."""
    missing = [key for key in CORPUS_BINDING_REQUIRED_KEYS if not binding.get(key)]
    if missing:
        return False, "corpus identity binding missing fields: " + ",".join(missing)
    if binding["normative_i4_bytes"] != "EXACT_CANONICAL_GIT_BLOB_BYTES":
        return False, "normative_i4_bytes must be EXACT_CANONICAL_GIT_BLOB_BYTES"
    if binding["classification"] not in ("LINE_ENDING_ONLY", "EXACT_BYTES"):
        return False, "unsupported corpus binding classification"
    return True, ""


def _git_line(*args: str) -> str | None:
    proc = subprocess.run(["git", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def _repo_relative_path(path: Path) -> str:
    """Repo-relative POSIX path for git object resolution."""
    repo_root = _git_line("rev-parse", "--show-toplevel")
    if repo_root is None:
        raise QualificationError("not inside a git repository")
    return os.path.relpath(
        path.resolve(), Path(repo_root).resolve()
    ).replace("\\", "/")


def verify_corpus_repo_identity(
    binding: dict[str, Any], corpus_path: Path
) -> dict[str, Any]:
    """FAIL CLOSED unless the corpus file is the exact frozen repo object.

    The binding must resolve to the same git blob object ID at the canonical
    governance-freeze commit and at HEAD (no content drift since freeze).
    Raw-byte equality against canonical_raw_sha256 is separately enforced by
    the I4 checker.
    """
    problems = []
    if not corpus_path.is_file():
        problems.append("corpus file missing")
    expected = binding.get("git_blob_object_id")
    for rev in (binding.get("canonical_commit"), "HEAD"):
        if not rev:
            problems.append("canonical_commit missing from binding")
            continue
        oid = _git_line("rev-parse", f"{rev}:{binding.get('path', '')}")
        if oid is None:
            problems.append(f"cannot resolve {rev}:{binding.get('path')}")
        elif oid != expected:
            problems.append(f"corpus blob identity mismatch at {rev}")
    return {"pass": not problems, "problems": problems}


def _materialize_canonical_corpus_bytes(
    binding: dict[str, Any],
) -> tuple[bool, bytes | None, str]:
    """Return the exact canonical git blob bytes for the frozen corpus."""
    ok, reason = _corpus_binding_valid(binding)
    if not ok:
        return False, None, reason
    oid = binding["git_blob_object_id"]
    proc = subprocess.run(["git", "cat-file", "blob", oid], capture_output=True)
    if proc.returncode != 0:
        return False, None, f"cannot read git blob {oid}"
    raw = proc.stdout
    if hashlib.sha256(raw).hexdigest() != binding["canonical_raw_sha256"]:
        return False, None, "materialized corpus bytes SHA mismatch"
    return True, raw, ""


def _run_verifier(verifier_command: Sequence[str], workspace: Path) -> dict[str, Any]:
    proc = __import__("subprocess").run(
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
        "stdout_sha256": hashlib.sha256(proc.stdout.encode("utf-8")).hexdigest(),
        "stderr_sha256": hashlib.sha256(proc.stderr.encode("utf-8")).hexdigest(),
        "identity_sha256": identity,
    }


def _verify_reviewer_c_gates(
    reviewer_c_gates: dict[str, Any], candidate_id: str
) -> dict[str, Any]:
    """Mechanical packet-integrity check of the frozen Reviewer-C packet.

    Amendment 05: reads the real frozen schema — top-level ``gates`` list of
    exactly 8 items with gate IDs exactly {G1..G8} (no missing/extra/duplicate),
    each with verdict PASS and the frozen gate-record contract fields
    (candidate_id, gate id, artifact_hashes_used, evidence), plus top-level
    candidate_id and verdict_summary == "ALL_G1_G8_PASS" consistency
    cross-checks. Does NOT re-judge substantive G1-G8 content.
    """
    problems = []
    gates = reviewer_c_gates.get("gates")
    if not isinstance(gates, list):
        return {
            "gate": "G1-G8",
            "pass": False,
            "reason": "reviewer_c_gates.gates must be a list",
        }
    if len(gates) != len(GATE_IDS):
        problems.append(f"gates count {len(gates)} != {len(GATE_IDS)}")
    gate_ids = [
        item.get("gate") for item in gates if isinstance(item, dict)
    ]
    if len(gate_ids) != len(set(gate_ids)):
        problems.append("duplicate gate id")
    if set(gate_ids) != set(GATE_IDS):
        problems.append("gate set is not exactly G1..G8")
    for item in gates:
        if not isinstance(item, dict):
            problems.append("gate record is not an object")
            continue
        gid = item.get("gate")
        if item.get("verdict") != "PASS":
            problems.append(f"gate {gid} verdict is not PASS")
        if item.get("candidate_id") != candidate_id:
            problems.append(f"gate {gid} candidate_id mismatch")
        if not item.get("evidence"):
            problems.append(f"gate {gid} missing evidence")
        if not isinstance(item.get("artifact_hashes_used"), dict):
            problems.append(f"gate {gid} missing artifact_hashes_used")
    if reviewer_c_gates.get("candidate_id") != candidate_id:
        problems.append("top-level candidate_id mismatch")
    if reviewer_c_gates.get("verdict_summary") != "ALL_G1_G8_PASS":
        problems.append("top-level verdict_summary mismatch")
    return {
        "gate": "G1-G8",
        "pass": not problems,
        "problems": problems,
    }


def _verify_role_bundle(
    *,
    expected_role: str,
    attestation: dict[str, Any],
    stage_freeze: dict[str, Any],
    attestation_canonical_sha256: str,
    candidate_id: str,
    additional_problems: Sequence[str] = (),
) -> dict[str, Any]:
    """Role, slot-range, producing-identity, and predecessor-attestation
    checks. Amendment 04: the predecessor binding is the SHA-256 of the
    canonical committed attestation bytes (Git blob at HEAD), NOT the
    Windows working-tree representation. Artifact binding checks are supplied
    via additional_problems by the caller (A: produced_artifact_hashes;
    B: candidate_artifact_manifest external binding).
    """
    problems = list(additional_problems)
    if attestation.get("role") != expected_role:
        problems.append(f"{expected_role} attestation role mismatch")
    slot_range = attestation.get("candidate_slot_range")
    parsed_range: tuple[str, str] | None = None
    if isinstance(slot_range, str):
        match = CANDIDATE_SLOT_RANGE_RE.fullmatch(slot_range)
        if match is not None:
            parsed_range = match.groups()
    elif (
        isinstance(slot_range, list)
        and len(slot_range) == 2
        and all(
            isinstance(value, str) and CANDIDATE_ID_RE.fullmatch(value)
            for value in slot_range
        )
    ):
        # Backward compatibility for pre-freeze synthetic fixtures. The
        # canonical formal representation is the frozen "C001-C216" string.
        parsed_range = (slot_range[0], slot_range[1])
    if parsed_range is None or parsed_range[0] > parsed_range[1]:
        problems.append(f"{expected_role} slot range malformed")
    elif not (parsed_range[0] <= candidate_id <= parsed_range[1]):
        problems.append(f"{expected_role} candidate not in slot range")
    if (
        stage_freeze.get("predecessor_attestation_sha256")
        != attestation_canonical_sha256
    ):
        problems.append(f"{expected_role} predecessor attestation SHA mismatch")
    if stage_freeze.get("producing_role_identity") != attestation.get(
        "execution_identity"
    ):
        problems.append(f"{expected_role} producing identity mismatch")
    return {
        "gate": "ROLE-" + expected_role,
        "pass": not problems,
        "problems": problems,
    }


def _author_a_produced_hash_problems(
    stage_freeze: dict[str, Any], statement_hash: str
) -> list[str]:
    """AUTHOR_A artifact binding stays on produced_artifact_hashes
    (unchanged frozen schema)."""
    produced = stage_freeze.get("produced_artifact_hashes", {})
    if produced.get("TASK-STATEMENT.json") != statement_hash:
        return ["AUTHOR_A artifact hash mismatch: TASK-STATEMENT.json"]
    return []


def _verify_author_b_manifest_binding(
    stage_freeze: dict[str, Any], manifest_raw_sha256: str
) -> list[str]:
    """AUTHOR_B artifact binding via the real frozen candidate_artifact_manifest
    external binding. FAIL CLOSED: no produced_artifact_hashes fallback."""
    binding = stage_freeze.get("candidate_artifact_manifest")
    if not isinstance(binding, dict):
        return [
            "AUTHOR_B candidate_artifact_manifest binding missing "
            "(fail closed; no produced_artifact_hashes fallback)"
        ]
    problems = []
    if binding.get("path") != "CANDIDATE-ARTIFACT-MANIFEST.json":
        problems.append("AUTHOR_B manifest binding path mismatch")
    if binding.get("raw_content_sha256") != manifest_raw_sha256:
        problems.append("AUTHOR_B manifest raw content SHA mismatch")
    return problems


def verify_author_b_manifest_repo_identity(
    stage_freeze: dict[str, Any],
    candidate_dir: Path,
) -> dict[str, Any]:
    """FAIL CLOSED unless the frozen candidate manifest git blob object ID
    resolves identically at artifact_commit:path and HEAD:path."""
    problems = []
    binding = stage_freeze.get("candidate_artifact_manifest")
    if not isinstance(binding, dict):
        return {
            "pass": False,
            "problems": ["candidate_artifact_manifest binding missing"],
        }
    frozen_blob = binding.get("git_blob_object_id")
    path = binding.get("path")
    repo_path = (
        _repo_relative_path(candidate_dir) + "/" + path
        if isinstance(path, str) and path
        else None
    )
    for rev in (stage_freeze.get("artifact_commit"), "HEAD"):
        if not rev:
            problems.append("AUTHOR_B artifact_commit missing")
            continue
        oid = _git_line("rev-parse", f"{rev}:{repo_path}") if repo_path else None
        if oid is None:
            problems.append(
                f"AUTHOR_B manifest blob unresolvable at {rev}:{repo_path}"
            )
        elif oid != frozen_blob:
            problems.append(f"AUTHOR_B manifest blob identity mismatch at {rev}")
    return {"pass": not problems, "problems": problems}


def _git_blob_bytes(repo_path: str) -> bytes | None:
    proc = subprocess.run(
        ["git", "cat-file", "blob", "HEAD:" + repo_path], capture_output=True
    )
    if proc.returncode != 0:
        return None
    return proc.stdout


def _canonical_attestation(attestation_path: Path) -> tuple[dict[str, Any], str]:
    """Amendment 04: role-attestation provenance reads the Git canonical
    committed bytes at HEAD:<repo-relative path>. Windows CRLF checkout bytes
    are irrelevant; unresolvable paths fail closed."""
    repo_rel = _repo_relative_path(attestation_path)
    blob = _git_blob_bytes(repo_rel)
    if blob is None:
        raise QualificationError(f"attestation not resolvable at HEAD:{repo_rel}")
    return json.loads(blob.decode("utf-8")), hashlib.sha256(blob).hexdigest()


def _verify_artifact_manifest(artifact_manifest: dict[str, Any]) -> dict[str, Any]:
    """P0-46: schema constraints on the frozen candidate artifact manifest."""
    problems = []
    for field in ("candidate_id", "verifier_command", "authored_artifacts",
                  "required_files", "artifact_hashes", "wrong_variant_dirs",
                  "wrong_variant_tree_hashes"):
        if field not in artifact_manifest:
            problems.append(f"missing {field}")
    if "wrong_variant_dirs" in artifact_manifest and len(
        artifact_manifest["wrong_variant_dirs"]
    ) != 2:
        problems.append("wrong_variant_dirs must be exactly 2")
    authored = set(artifact_manifest.get("authored_artifacts", []))
    required = set(artifact_manifest.get("required_files", []))
    if not authored.issubset(required):
        problems.append("authored_artifacts must be subset of required_files")
    variant_dirs = artifact_manifest.get("wrong_variant_dirs", [])
    variant_hashes = artifact_manifest.get("wrong_variant_tree_hashes", {})
    if set(variant_hashes) != set(variant_dirs):
        problems.append(
            "wrong_variant_tree_hashes must cover exactly wrong_variant_dirs"
        )
    declared = artifact_manifest.get("artifact_hashes", {})
    if set(declared) != required:
        problems.append("artifact_hashes must cover exactly required_files")
    return {
        "gate": "ARTIFACT-MANIFEST",
        "pass": not problems,
        "problems": problems,
    }


def mechanical_i1_i8(
    *,
    governance_freeze: dict[str, Any],
    slot_manifest: dict[str, Any],
    prior_task_corpus_binding: dict[str, Any],
    canonical_corpus_bytes: bytes | None,
    candidate_dir: Path,
    author_a_stage_freeze: dict[str, Any],
) -> list[dict[str, Any]]:
    """Mechanical I1-I8 gates only; no verdict, no qualification record.

    Shares the exact loader/gate implementation used by qualify(). This is
    the mechanical-only execution path authorized for the pre-qualification
    I1-I8 run.
    """
    artifact_manifest = loader.load_manifest(candidate_dir)
    binding = loader.derive_binding(artifact_manifest)
    statement = _load(candidate_dir / "TASK-STATEMENT.json")
    stmt_path = candidate_dir / "TASK-STATEMENT.json"
    statement_hash = _sha256_file(stmt_path)

    # I1: statement hash from Author A's AUTHORING_STAGE_HASH_FREEZE
    a_produced = author_a_stage_freeze.get("produced_artifact_hashes", {})
    i1 = {
        "gate": "I1",
        "pass": a_produced.get("TASK-STATEMENT.json") == statement_hash,
        "actual": statement_hash,
        "expected": a_produced.get("TASK-STATEMENT.json"),
    }

    # I2 exact slot match
    i2 = gates.i2_exact_slot_match(statement, slot_manifest)

    # I3 structural consistency
    fixture_text = loader.fixture_text(candidate_dir)
    identifiers = _derive_load_bearing_identifiers(
        statement["authoritative_statement"]
    )
    i3 = gates.i3_structural_consistency(
        statement["authoritative_statement"], fixture_text, identifiers
    )

    # I4 freshness fingerprint (Amendment 03: frozen corpus identity binding)
    binding_ok, binding_reason = _corpus_binding_valid(prior_task_corpus_binding)
    if not binding_ok:
        i4 = {"gate": "I4", "pass": False, "reason": binding_reason}
    elif canonical_corpus_bytes is None:
        i4 = {
            "gate": "I4",
            "pass": False,
            "reason": "canonical corpus bytes not materialized",
        }
    else:
        i4 = gates.i4_freshness_fingerprint_bytes(
            statement["authoritative_statement"],
            canonical_corpus_bytes,
            prior_task_corpus_binding["canonical_raw_sha256"],
        )

    # I5 outcome/sensitivity leakage scan (all authored bytes + statement)
    artifact_bytes: dict[str, bytes] = {}
    for name in [*binding["authored_artifacts"], "TASK-STATEMENT.json"]:
        p = candidate_dir / name
        if p.is_file():
            artifact_bytes[name] = p.read_bytes()
    i5 = gates.i5_outcome_leakage_scan(artifact_bytes)

    # I6 verifier determinism (3 clean runs, identity incl returncode)
    canon_rel = loader.canonical_text_workspace(artifact_manifest)
    canon_ws = candidate_dir / canon_rel
    verifier_command = loader.resolve_verifier_command(
        binding["verifier_command"], candidate_dir, canon_ws,
        include_workspace=False,
    )
    i6 = gates.i6_verifier_determinism(
        verifier_command, canon_ws, workspace_arg=loader.to_wsl_path
    )

    # I7 artifact hash completeness
    declared = binding["artifact_hashes"]
    files = {}
    for name in binding["required_files"]:
        p = candidate_dir / name
        if p.is_file():
            files[name] = p
    i7 = gates.i7_artifact_hash_completeness(
        files, declared, binding["required_files"]
    )

    # I8 two wrong-variant workspaces rejected
    variant_paths = [candidate_dir / name for name in binding["wrong_variant_dirs"]]
    i8 = gates.i8_targeted_wrong_variants_fail(
        verifier_command,
        variant_paths,
        binding["wrong_variant_tree_hashes"],
        workspace_arg=loader.to_wsl_path,
    )

    return [i1, i2, i3, i4, i5, i6, i7, i8]


def qualify(
    *,
    governance_freeze: dict[str, Any],
    slot_manifest: dict[str, Any],
    candidate_manifest: dict[str, Any],
    domain_catalog: dict[str, Any],
    domain_pool: dict[str, Any],
    prior_task_corpus_binding: dict[str, Any],
    canonical_corpus_bytes: bytes | None,
    candidate_dir: Path,
    author_a_attestation: dict[str, Any],
    author_a_attestation_canonical_sha256: str,
    author_a_stage_freeze: dict[str, Any],
    author_b_attestation: dict[str, Any],
    author_b_attestation_canonical_sha256: str,
    author_b_stage_freeze: dict[str, Any],
    reviewer_c_gates: dict[str, Any],
) -> dict[str, Any]:
    artifact_manifest = loader.load_manifest(candidate_dir)
    try:
        binding = loader.derive_binding(artifact_manifest)
    except loader.PackageInterfaceError as exc:
        return {
            "candidate_id": artifact_manifest.get("candidate_id"),
            "verdict": "UNQUALIFIED",
            "gates": [{"gate": "PACKAGE-INTERFACE", "pass": False,
                       "reason": str(exc)}],
        }
    statement = _load(candidate_dir / "TASK-STATEMENT.json")
    candidate_id = statement["candidate_id"]
    stmt_path = candidate_dir / "TASK-STATEMENT.json"

    # --- frozen-input binding (P0-41) ---
    if artifact_manifest.get("candidate_id") != candidate_id:
        raise QualificationError("artifact manifest candidate mismatch")

    # I2 exact slot match from frozen manifests
    i2 = gates.i2_exact_slot_match(statement, slot_manifest)
    if not i2["pass"]:
        return {"candidate_id": candidate_id, "verdict": "UNQUALIFIED", "gates": [i2]}

    # Validate candidate/domain manifests against the slot manifest.
    slot_candidates = {c["candidate_id"]: c for c in slot_manifest["candidates"]}
    if candidate_id not in slot_candidates:
        raise QualificationError("candidate not in slot manifest")
    frozen_domain = slot_candidates[candidate_id]["domain_class"]
    if statement.get("domain_class") != frozen_domain:
        raise QualificationError("statement domain_class mismatch")
    if domain_pool.get("mapping", {}).get(candidate_id) != frozen_domain:
        raise QualificationError("domain pool mapping mismatch")
    catalog_classes = {d["domain_class"] for d in domain_catalog.get("domains", [])}
    if frozen_domain not in catalog_classes:
        raise QualificationError("domain not in catalog")
    if candidate_manifest.get("candidates") != slot_manifest["candidates"]:
        raise QualificationError("candidate manifest mismatch")

    # Role provenance (P0-45)
    statement_hash = _sha256_file(stmt_path)
    role_a = _verify_role_bundle(
        expected_role="AUTHOR_A",
        attestation=author_a_attestation,
        stage_freeze=author_a_stage_freeze,
        attestation_canonical_sha256=author_a_attestation_canonical_sha256,
        candidate_id=candidate_id,
        additional_problems=_author_a_produced_hash_problems(
            author_a_stage_freeze, statement_hash
        ),
    )
    manifest_hash = _sha256_file(candidate_dir / "CANDIDATE-ARTIFACT-MANIFEST.json")
    role_b = _verify_role_bundle(
        expected_role="AUTHOR_B",
        attestation=author_b_attestation,
        stage_freeze=author_b_stage_freeze,
        attestation_canonical_sha256=author_b_attestation_canonical_sha256,
        candidate_id=candidate_id,
        additional_problems=_verify_author_b_manifest_binding(
            author_b_stage_freeze, manifest_hash
        ),
    )
    role_gates = [role_a, role_b]
    if not all(g["pass"] for g in role_gates):
        return {"candidate_id": candidate_id, "verdict": "UNQUALIFIED",
                "gates": role_gates}

    # --- Reviewer C G1-G8 (P0-40) ---
    g_gates = _verify_reviewer_c_gates(reviewer_c_gates, candidate_id)
    if not g_gates["pass"]:
        return {"candidate_id": candidate_id, "verdict": "UNQUALIFIED",
                "gates": [g_gates]}

    # --- Mechanical I1-I8 ---
    # I1: statement hash from Author A's AUTHORING_STAGE_HASH_FREEZE (P0-44)
    a_produced = author_a_stage_freeze.get("produced_artifact_hashes", {})
    i1 = {
        "gate": "I1",
        "pass": a_produced.get("TASK-STATEMENT.json") == statement_hash,
        "actual": statement_hash,
        "expected": a_produced.get("TASK-STATEMENT.json"),
    }

    fixture_text = loader.fixture_text(candidate_dir)
    identifiers = _derive_load_bearing_identifiers(
        statement["authoritative_statement"]
    )
    i3 = gates.i3_structural_consistency(
        statement["authoritative_statement"], fixture_text, identifiers
    )
    binding_ok, binding_reason = _corpus_binding_valid(prior_task_corpus_binding)
    if not binding_ok:
        i4 = {"gate": "I4", "pass": False, "reason": binding_reason}
    elif canonical_corpus_bytes is None:
        i4 = {
            "gate": "I4",
            "pass": False,
            "reason": "canonical corpus bytes not materialized",
        }
    else:
        i4 = gates.i4_freshness_fingerprint_bytes(
            statement["authoritative_statement"],
            canonical_corpus_bytes,
            prior_task_corpus_binding["canonical_raw_sha256"],
        )

    # I5: ALL candidate authored bytes enumerated from the artifact manifest.
    artifact_bytes: dict[str, bytes] = {}
    for name in [*binding["authored_artifacts"], "TASK-STATEMENT.json"]:
        p = candidate_dir / name
        if p.is_file():
            artifact_bytes[name] = p.read_bytes()
    i5 = gates.i5_outcome_leakage_scan(artifact_bytes)

    # I6: three clean-workspace runs (each run its own clean dir), identity
    # includes returncode.
    canon_rel = loader.canonical_text_workspace(artifact_manifest)
    canon_ws = candidate_dir / canon_rel
    verifier_command = loader.resolve_verifier_command(
        binding["verifier_command"], candidate_dir, canon_ws,
        include_workspace=False,
    )
    i6 = gates.i6_verifier_determinism(
        verifier_command, canon_ws, workspace_arg=loader.to_wsl_path
    )

    # I7: presence + recomputed SHA equality (from artifact manifest hashes)
    declared = binding["artifact_hashes"]
    files = {}
    for name in binding["required_files"]:
        p = candidate_dir / name
        if p.is_file():
            files[name] = p
    i7 = gates.i7_artifact_hash_completeness(
        files, declared, binding["required_files"]
    )

    # I8: two G4 wrong-variant complete workspaces, each run separately.
    variant_dirs = binding["wrong_variant_dirs"]
    variant_paths = [candidate_dir / name for name in variant_dirs]
    i8 = gates.i8_targeted_wrong_variants_fail(
        verifier_command,
        variant_paths,
        binding["wrong_variant_tree_hashes"],
        workspace_arg=loader.to_wsl_path,
    )

    mechanical = [i1, i2, i3, i4, i5, i6, i7, i8]
    verdict = (
        "QUALIFIED"
        if g_gates["pass"] and all(g["pass"] for g in mechanical)
        else "UNQUALIFIED"
    )
    return {
        "candidate_id": candidate_id,
        "stratum_id": statement["stratum_id"],
        "verdict": verdict,
        "gate_records": {
            "G1-G8": reviewer_c_gates,
            "I1-I8": mechanical,
        },
        "artifact_hashes": {
            name: _sha256_file(path) for name, path in files.items()
        },
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--governance-freeze", type=Path, required=True)
    parser.add_argument("--slot-manifest", type=Path, required=True)
    parser.add_argument("--candidate-manifest", type=Path, required=True)
    parser.add_argument("--domain-catalog", type=Path, required=True)
    parser.add_argument("--domain-pool", type=Path, required=True)
    parser.add_argument("--prior-task-corpus", type=Path, required=True)
    parser.add_argument("--prior-task-corpus-binding", type=Path, required=True)
    parser.add_argument("--candidate-dir", type=Path, required=True)
    parser.add_argument("--author-a-attestation", type=Path, required=True)
    parser.add_argument("--author-a-stage-freeze", type=Path, required=True)
    parser.add_argument("--author-b-attestation", type=Path, required=True)
    parser.add_argument("--author-b-stage-freeze", type=Path, required=True)
    parser.add_argument("--reviewer-c-gates", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    corpus_binding = _load(args.prior_task_corpus_binding)
    corpus_identity = verify_corpus_repo_identity(corpus_binding, args.prior_task_corpus)
    if not corpus_identity["pass"]:
        raise QualificationError(
            "corpus identity FAIL: " + "; ".join(corpus_identity["problems"])
        )
    materialized, canonical_corpus_bytes, materialize_reason = (
        _materialize_canonical_corpus_bytes(corpus_binding)
    )
    if not materialized:
        raise QualificationError("corpus materialization FAIL: " + materialize_reason)

    author_a_attestation, author_a_attestation_canonical_sha256 = (
        _canonical_attestation(args.author_a_attestation)
    )
    author_b_attestation, author_b_attestation_canonical_sha256 = (
        _canonical_attestation(args.author_b_attestation)
    )
    author_b_stage_freeze = _load(args.author_b_stage_freeze)
    author_b_manifest_identity = verify_author_b_manifest_repo_identity(
        author_b_stage_freeze, args.candidate_dir
    )
    if not author_b_manifest_identity["pass"]:
        raise QualificationError(
            "AUTHOR_B manifest identity FAIL: "
            + "; ".join(author_b_manifest_identity["problems"])
        )

    result = qualify(
        governance_freeze=_load(args.governance_freeze),
        slot_manifest=_load(args.slot_manifest),
        candidate_manifest=_load(args.candidate_manifest),
        domain_catalog=_load(args.domain_catalog),
        domain_pool=_load(args.domain_pool),
        prior_task_corpus_binding=corpus_binding,
        canonical_corpus_bytes=canonical_corpus_bytes,
        candidate_dir=args.candidate_dir,
        author_a_attestation=author_a_attestation,
        author_a_attestation_canonical_sha256=author_a_attestation_canonical_sha256,
        author_a_stage_freeze=_load(args.author_a_stage_freeze),
        author_b_attestation=author_b_attestation,
        author_b_attestation_canonical_sha256=author_b_attestation_canonical_sha256,
        author_b_stage_freeze=author_b_stage_freeze,
        reviewer_c_gates=_load(args.reviewer_c_gates),
    )
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except QualificationError as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        raise SystemExit(2)
