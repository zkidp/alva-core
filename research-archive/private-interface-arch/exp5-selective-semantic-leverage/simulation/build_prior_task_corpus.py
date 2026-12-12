#!/usr/bin/env python3
"""Build the frozen E5 prior-task freshness corpus (P0-38).

Extracts normalized task-statement text from prior experiments (exp4 and
confirmatory-01) into a single frozen JSON artifact. Does NOT include E4
trajectories, failed-run traces, or repair patterns. The corpus file's raw
bytes SHA-256 is frozen and must be supplied to the I4 checker.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Sequence


def normalize(text: str) -> str:
    text = re.sub(r"[^A-Za-z0-9_ ]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def collect_exp4_statements(path: Path) -> dict[str, str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    statements = payload["statements"]
    return {f"exp4-{k}": normalize(v) for k, v in statements.items()}


def collect_confirmatory_task_mds(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for task_dir in sorted(root.iterdir()):
        if not task_dir.is_dir():
            continue
        task_md = task_dir / "TASK.md"
        if task_md.is_file():
            out[f"confirm01-{task_dir.name}"] = normalize(task_md.read_text(encoding="utf-8"))
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp4-statements", type=Path, required=True)
    parser.add_argument("--confirmatory-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    corpus: dict[str, str] = {}
    corpus.update(collect_exp4_statements(args.exp4_statements))
    corpus.update(collect_confirmatory_task_mds(args.confirmatory_root))
    payload = {
        "manifest": "E5_PRIOR_TASK_FRESHNESS_CORPUS",
        "version": 1,
        "normalization": "lowercase; non-alphanumeric/underscore to space; collapse whitespace",
        "prior_tasks": corpus,
    }
    args.output.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    raw_sha = hashlib.sha256(args.output.read_bytes()).hexdigest()
    print(f"corpus written: {args.output}")
    print(f"raw bytes SHA256: {raw_sha}")
    print(f"prior tasks: {len(corpus)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
