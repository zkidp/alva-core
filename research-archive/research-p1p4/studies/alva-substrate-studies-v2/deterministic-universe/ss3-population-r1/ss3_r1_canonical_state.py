#!/usr/bin/env python3
"""Canonical, path-relative byte comparator for SS3 R1 project states."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def canonical_state_sha256(project: Path) -> str:
    rows = [{"path": path.relative_to(project).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(project.rglob("*")) if path.is_file()]
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
