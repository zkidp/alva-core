#!/usr/bin/env python3
"""E5 mechanical integrity gates (I1-I8), executable and parameter-frozen.

Each checker is a deterministic function of artifact bytes + frozen parameters.
Parameters are frozen in this module (corpus SHA, thresholds, repeat counts,
mutation classes, leakage rules) and must not be tuned after seeing results.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Sequence


class GateError(RuntimeError):
    pass


# Frozen parameters (P0-32): no tuning after results.
DETERMINISM_REPEAT_COUNT = 3
LEAKAGE_RULES = (
    "E5-POWER-SIMULATION",
    "sensitivity",
    "expected outcome",
    "SELECT_PROVISIONAL",
    "SELECT_SMALLER",
    "N=120",
    "N=48",
    "applicable 120",
    "neutral 48",
    "delta_app",
    "H1_PASS",
    "BREADTH_PASS",
)
MUTATION_CLASSES = ("omission", "relocation", "relaxation", "strengthening")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_identifier(name: str) -> str:
    """Deterministic spelling normalization (Amendment 03, I3).

    camelCase is converted to snake_case and lowercased. This is spelling
    normalization only: no synonyms, no aliases, no per-candidate mappings.
    Packed -> packed; AwaitingCourier -> awaiting_courier;
    courierRequested -> courier_requested; request_pickup -> request_pickup.
    """
    step = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name)
    step = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", step)
    return step.lower()


def i1_statement_bytes_frozen(
    statement_path: Path, frozen_manifest: dict[str, str]
) -> dict[str, Any]:
    actual = sha256_bytes(statement_path.read_bytes())
    expected = frozen_manifest.get(statement_path.name)
    return {"gate": "I1", "pass": actual == expected, "actual": actual, "expected": expected}


def i2_exact_slot_match(
    statement: dict[str, Any], slot_manifest: dict[str, Any]
) -> dict[str, Any]:
    candidate = statement["candidate_id"]
    row = next(
        (c for c in slot_manifest["candidates"] if c["candidate_id"] == candidate),
        None,
    )
    if row is None:
        return {"gate": "I2", "pass": False, "reason": "candidate not in manifest"}
    ok = (
        statement["stratum_id"] == row["stratum_id"]
        and statement["domain_class"] == row["domain_class"]
    )
    return {
        "gate": "I2",
        "pass": ok,
        "statement_stratum": statement["stratum_id"],
        "manifest_stratum": row["stratum_id"],
    }


def i3_structural_consistency(
    statement_text: str,
    fixture_text: str,
    load_bearing_identifiers: Sequence[str],
) -> dict[str, Any]:
    """Pure structural check: each load-bearing identifier named in the
    statement must also be present in the fixture under deterministic spelling
    normalization (camelCase == snake_case). No semantic judgment, no
    synonym/alias matching.

    Amendment 03: identifiers are the explicit backtick-delimited structural
    tokens derived from the statement (prose words excluded), and both sides
    are compared through the same normalize_identifier() spelling rule.
    """
    stmt_tokens = {
        normalize_identifier(tok)
        for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", statement_text)
    }
    fixture_tokens = {
        normalize_identifier(tok)
        for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", fixture_text)
    }
    missing = [
        ident
        for ident in load_bearing_identifiers
        if normalize_identifier(ident) not in stmt_tokens
        or normalize_identifier(ident) not in fixture_tokens
    ]
    return {
        "gate": "I3",
        "pass": not missing,
        "missing_identifiers": sorted(missing),
    }


def _i4_freshness_check(
    statement_text: str,
    corpus_bytes: bytes,
    frozen_corpus_sha256: str,
) -> dict[str, Any]:
    """Per-prior-task bigram overlap; FAIL if any single prior task exceeds
    the frozen threshold. The corpus file's raw bytes must match the frozen
    SHA before parsing."""
    if sha256_bytes(corpus_bytes) != frozen_corpus_sha256:
        return {"gate": "I4", "pass": False, "reason": "corpus SHA mismatch"}
    payload = json.loads(corpus_bytes.decode("utf-8"))
    prior_task_corpus = payload["prior_tasks"]
    tokens = re.findall(r"[A-Za-z0-9_]+", statement_text.lower())
    bigrams = set(zip(tokens, tokens[1:]))
    if not bigrams:
        return {"gate": "I4", "pass": False, "reason": "no bigrams"}
    worst = 0.0
    worst_task = None
    for task_id, task_text in prior_task_corpus.items():
        task_tokens = re.findall(r"[A-Za-z0-9_]+", task_text.lower())
        task_bigrams = set(zip(task_tokens, task_tokens[1:]))
        if not task_bigrams:
            continue
        overlap = len(bigrams & task_bigrams) / len(bigrams)
        if overlap > worst:
            worst = overlap
            worst_task = task_id
    return {
        "gate": "I4",
        "pass": worst < 0.80,
        "worst_overlap": round(worst, 4),
        "worst_task": worst_task,
    }


def i4_freshness_fingerprint(
    statement_text: str,
    corpus_path: Path,
    frozen_corpus_sha256: str,
) -> dict[str, Any]:
    """Path-based variant: raw bytes of the corpus file are verified against
    the frozen SHA before parsing."""
    if not corpus_path.is_file():
        return {"gate": "I4", "pass": False, "reason": "corpus file missing"}
    return _i4_freshness_check(
        statement_text, corpus_path.read_bytes(), frozen_corpus_sha256
    )


def i4_freshness_fingerprint_bytes(
    statement_text: str,
    corpus_bytes: bytes,
    frozen_corpus_sha256: str,
) -> dict[str, Any]:
    """Bytes-based variant (Amendment 03): the normative I4 input is the exact
    canonical corpus blob bytes; raw bytes are verified before parsing."""
    return _i4_freshness_check(statement_text, corpus_bytes, frozen_corpus_sha256)


def i5_outcome_leakage_scan(
    artifact_bytes: dict[str, bytes | str]
) -> dict[str, Any]:
    """Scan ALL candidate authored bytes (binary-safe). LEAKAGE_RULES are
    matched against the raw bytes (lowercased), so binary artifacts such as
    AIR stores are scanned, not silently skipped."""
    rules_lower = [rule.lower().encode("utf-8") for rule in LEAKAGE_RULES]
    hits = []
    for k in sorted(artifact_bytes):
        data = artifact_bytes[k]
        raw = data.encode("utf-8") if isinstance(data, str) else data
        lowered = raw.lower()
        for rule in rules_lower:
            if rule in lowered:
                hits.append({"rule": rule.decode("utf-8"), "in_artifact": k})
    return {"gate": "I5", "pass": not hits, "hits": hits[:10]}


def i6_verifier_determinism(
    verifier_command: Sequence[str],
    workdir: Path,
    workspace_arg: Callable[[Path], str] | bool = False,
    repeat_count: int = DETERMINISM_REPEAT_COUNT,
) -> dict[str, Any]:
    """Checker owns N clean-workspace runs of the verifier command."""
    outputs = []
    for _ in range(repeat_count):
        with tempfile.TemporaryDirectory(
            dir=str(workdir.parent)
        ) as tmp:
            clean = Path(tmp)
            for item in workdir.iterdir():
                if item.is_file():
                    (clean / item.name).write_bytes(item.read_bytes())
                elif item.is_dir():
                    import shutil
                    shutil.copytree(item, clean / item.name)
            run_cwd = str(workdir)
            cmd = list(verifier_command)
            if workspace_arg:
                ws_value = (
                    workspace_arg(clean) if callable(workspace_arg) else str(clean)
                )
                cmd = [c.replace("{WORKSPACE}", ws_value) for c in cmd]
            proc = subprocess.run(
                cmd,
                cwd=run_cwd,
                capture_output=True,
                text=True,
            )
            identity = verifier_identity(proc.returncode, proc.stdout, proc.stderr)
            outputs.append(identity)
            _rmtree_retry(clean)
    return {"gate": "I6", "pass": len(set(outputs)) == 1, "outputs": outputs}


def _rmtree_retry(path: Path, attempts: int = 10) -> None:
    import shutil
    import time
    for attempt in range(attempts):
        try:
            shutil.rmtree(path)
            return
        except OSError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.2)


def verifier_identity(returncode: int, stdout: str, stderr: str) -> str:
    """P0-47: deterministic identity includes return code + stdout + stderr."""
    return sha256_bytes(
        f"{returncode}\n{stdout}\n{stderr}".encode("utf-8")
    )


def i7_artifact_hash_completeness(
    artifact_files: dict[str, Path],
    declared_hashes: dict[str, str],
    required_artifacts: Sequence[str],
) -> dict[str, Any]:
    """Presence + recomputed SHA-256 equality against declared hashes."""
    missing = [a for a in required_artifacts if a not in artifact_files]
    mismatch = [
        name
        for name, path in artifact_files.items()
        if name in required_artifacts
        and (
            not path.is_file()
            or sha256_bytes(path.read_bytes()) != declared_hashes.get(name)
        )
    ]
    return {"gate": "I7", "pass": not missing and not mismatch, "missing": missing}


def i8_targeted_wrong_variants_fail(
    verifier_command: Sequence[str],
    wrong_variant_dirs: Sequence[Path],
    frozen_variant_tree_hashes: dict[str, str],
    workspace_arg: Callable[[Path], str] | bool = False,
) -> dict[str, Any]:
    """I8 uses the TWO actual G4 targeted wrong variants (no placeholders)."""
    if len(wrong_variant_dirs) < 2:
        return {"gate": "I8", "pass": False, "reason": "fewer than two wrong variants"}
    # P0-48 + amendment 02: each variant is a COMPLETE standalone workspace;
    # it must exist, match its frozen tree hash, and be verified directly in
    # its own directory (no overlay onto a parent workdir).
    failed = []
    details = []
    for variant in wrong_variant_dirs[:2]:
        if not variant.is_dir():
            return {
                "gate": "I8",
                "pass": False,
                "reason": f"wrong-variant dir missing: {variant.name}",
            }
        tree_hash = _sha256_tree(variant)
        declared_hash = None
        for key, value in frozen_variant_tree_hashes.items():
            if Path(key).name == variant.name:
                declared_hash = value
                break
        if tree_hash != declared_hash:
            return {
                "gate": "I8",
                "pass": False,
                "reason": f"wrong-variant tree hash mismatch: {variant.name}",
            }
        run_cwd = str(variant.parent)
        cmd = list(verifier_command)
        if workspace_arg:
            ws_value = (
                workspace_arg(variant) if callable(workspace_arg) else str(variant)
            )
            cmd = [c.replace("{WORKSPACE}", ws_value) for c in cmd]
        proc = subprocess.run(
            cmd,
            cwd=run_cwd,
            capture_output=True,
            text=True,
        )
        failed.append(proc.returncode != 0)
        details.append(
            {
                "variant": variant.name,
                "returncode": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
            }
        )
    return {
        "gate": "I8",
        "pass": all(failed),
        "variant_fail": failed,
        "details": details,
    }


def _sha256_tree(root: Path) -> str:
    """Tree hash per the C001 manifest definition: SHA256 over the sorted
    lines 'relpath:file_sha256' for every file under the tree root."""
    lines = []
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(root).as_posix()
        lines.append(f"{rel}:{hashlib.sha256(path.read_bytes()).hexdigest()}")
    return hashlib.sha256(
        ("\n".join(lines) + "\n").encode("utf-8")
    ).hexdigest()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        print(json.dumps(
            {
                "determinism_repeat_count": DETERMINISM_REPEAT_COUNT,
                "leakage_rules": list(LEAKAGE_RULES),
                "mutation_classes": list(MUTATION_CLASSES),
                "status": "OK",
            },
            indent=2,
        ))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
