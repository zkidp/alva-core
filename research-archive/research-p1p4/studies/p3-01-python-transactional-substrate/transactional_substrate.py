"""Research-only source-authoritative transaction prototype for P3-01."""
from __future__ import annotations

import difflib
import hashlib
import json
import os
from pathlib import Path
import py_compile
import shutil


def source_revision(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix in {".py", ".json", ".toml"}:
            rel = path.relative_to(root).as_posix().encode()
            data = path.read_bytes()
            digest.update(len(rel).to_bytes(4, "big")); digest.update(rel)
            digest.update(len(data).to_bytes(8, "big")); digest.update(data)
    return digest.hexdigest()


def python_check(root: Path) -> dict:
    errors = []
    for path in sorted(root.rglob("*.py")):
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append({"path": path.relative_to(root).as_posix(),
                           "category": "PYTHON_COMPILE", "message": str(exc)})
    return {"status": "PASS" if not errors else "FAIL", "diagnostics": errors}


class SourceStore:
    """Immutable Python source versions selected by an atomically replaced pointer."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.versions = self.root / "versions"
        self.transactions = self.root / "transactions"
        self.pointer = self.root / "CURRENT"

    def initialize(self, source: Path) -> str:
        if self.pointer.exists():
            raise RuntimeError("STORE_ALREADY_INITIALIZED")
        self.versions.mkdir(parents=True); self.transactions.mkdir()
        revision = source_revision(source)
        shutil.copytree(source, self.versions / revision, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        self._publish_pointer(revision)
        return revision

    def _publish_pointer(self, revision: str) -> None:
        pending = self.root / "CURRENT.pending"
        pending.write_text(revision + "\n", encoding="ascii", newline="\n")
        os.replace(pending, self.pointer)

    @property
    def current_revision(self) -> str:
        return self.pointer.read_text(encoding="ascii").strip()

    @property
    def current_source(self) -> Path:
        return self.versions / self.current_revision

    def begin(self, base_revision: str) -> "Transaction":
        if base_revision != self.current_revision:
            raise ValueError("STALE_BASE_REVISION")
        transaction_id = f"tx-{len(list(self.transactions.iterdir())) + 1:04d}"
        staging = self.transactions / transaction_id
        shutil.copytree(self.versions / base_revision, staging, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        return Transaction(self, transaction_id, base_revision, staging)

    def install_external_tree(self, source: Path, expected_base_revision: str) -> dict:
        if expected_base_revision != self.current_revision:
            return {"ok": False, "error": "STALE_BASE_REVISION"}
        check = python_check(source)
        if check["status"] != "PASS":
            return {"ok": False, "error": "EXTERNAL_CHECK_FAILED", "check": check}
        revision = source_revision(source)
        destination = self.versions / revision
        if not destination.exists():
            pending = self.versions / (revision + ".pending")
            shutil.copytree(source, pending, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            os.replace(pending, destination)
        if expected_base_revision != self.current_revision:
            return {"ok": False, "error": "STALE_BASE_REVISION"}
        self._publish_pointer(revision)
        return {"ok": True, "revision": revision, "check": check,
                "publication": "ATOMIC_SOURCE_VERSION_POINTER_SWAP"}


class Transaction:
    def __init__(self, store: SourceStore, transaction_id: str, base_revision: str, staging: Path):
        self.store, self.transaction_id = store, transaction_id
        self.base_revision, self.staging = base_revision, staging
        self.staged_edits = 0
        self.committed = False

    def _guard(self) -> None:
        if self.committed:
            raise RuntimeError("TRANSACTION_TERMINATED")
        if self.store.current_revision != self.base_revision:
            raise ValueError("STALE_BASE_REVISION")

    def stage_exact_patch(self, path: str, old: str, new: str) -> dict:
        self._guard()
        relative = Path(path)
        if relative.is_absolute() or ".." in relative.parts or relative.suffix != ".py":
            return {"ok": False, "error": "PATH_NOT_ALLOWED"}
        target = self.staging / relative
        if not target.is_file():
            return {"ok": False, "error": "PATH_NOT_FOUND"}
        text = target.read_text(encoding="utf-8")
        count = text.count(old)
        if count != 1:
            return {"ok": False, "error": "EXACT_MATCH_COUNT", "actual": count, "expected": 1}
        target.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
        self.staged_edits += 1
        check = python_check(self.staging)
        return {"ok": True, "staged": True, "staged_edits": self.staged_edits,
                "staged_revision": source_revision(self.staging), "immediate_transaction_check": check}

    def bounded_diff(self, max_utf8_bytes: int) -> dict:
        self._guard()
        chunks = []
        base = self.store.versions / self.base_revision
        paths = sorted({p.relative_to(base) for p in base.rglob("*.py")} |
                       {p.relative_to(self.staging) for p in self.staging.rglob("*.py")})
        for rel in paths:
            before = (base / rel).read_text(encoding="utf-8").splitlines(True) if (base / rel).exists() else []
            after = (self.staging / rel).read_text(encoding="utf-8").splitlines(True) if (self.staging / rel).exists() else []
            chunks.extend(difflib.unified_diff(before, after, f"a/{rel.as_posix()}", f"b/{rel.as_posix()}"))
        value = "".join(chunks)
        size = len(value.encode("utf-8"))
        if size > max_utf8_bytes:
            return {"ok": False, "error": "TOO_BROAD", "candidate_utf8_bytes": size,
                    "max_utf8_bytes": max_utf8_bytes}
        return {"ok": True, "diff": value, "utf8_bytes": size}

    def check(self) -> dict:
        self._guard()
        return python_check(self.staging)

    def commit(self) -> dict:
        self._guard()
        check = python_check(self.staging)
        if check["status"] != "PASS":
            return {"ok": False, "error": "COMMIT_CHECK_FAILED", "commit_time_check": check}
        revision = source_revision(self.staging)
        destination = self.store.versions / revision
        if not destination.exists():
            pending = self.store.versions / (revision + ".pending")
            shutil.copytree(self.staging, pending, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            os.replace(pending, destination)
        if self.store.current_revision != self.base_revision:
            return {"ok": False, "error": "STALE_BASE_REVISION"}
        self.store._publish_pointer(revision)
        self.committed = True
        return {"ok": True, "revision": revision, "commit_time_check": check,
                "publication": "ATOMIC_SOURCE_VERSION_POINTER_SWAP"}
