#!/usr/bin/env python3
"""Extract the frozen per-task statements from TASK-CARDS.md.

Statements are the exact natural-language sentences from each task card's
`- Statement: "..."` block (continuation lines joined with a single space).
Output is TASK-STATEMENTS.json, the byte source for the formal runner's
per-cell model input (identical across arms).
"""
from __future__ import annotations

import json
import re
from pathlib import Path


HEADER = re.compile(r"^### (A\w+) -")
STATEMENT = re.compile(r'^-\s*Statement:\s*"(.*)$')


def extract(cards: Path) -> dict:
    statements: dict[str, str] = {}
    task_id = None
    current: list[str] | None = None
    for raw in cards.read_text(encoding="utf-8").splitlines():
        header = HEADER.match(raw.strip())
        if header:
            task_id = header.group(1)
            current = None
            continue
        if task_id is None:
            continue
        if current is None:
            match = STATEMENT.match(raw)
            if match:
                current = [match.group(1)]
                if raw.rstrip().endswith('"'):
                    text = " ".join(current)
                    text = text[:-1] if text.endswith('"') else text
                    text = " ".join(text.split())
                    statements[task_id] = text
                    current = None
            continue
        current.append(raw.strip())
        if raw.rstrip().endswith('"'):
            text = " ".join(current)
            text = text[:-1] if text.endswith('"') else text
            text = " ".join(text.split())
            statements[task_id] = text
            current = None
    return statements


def main() -> int:
    base = Path(__file__).resolve().parent
    cards = base / "TASK-CARDS.md"
    statements = extract(cards)
    expected = {
        "A01", "A02", "A03", "A04", "A05", "A06",
        "A07", "A08", "A09", "A10", "A11", "A12R",
    }
    if set(statements) != expected:
        raise SystemExit(
            f"expected {len(expected)} statements, got {len(statements)}; "
            f"missing={sorted(expected - set(statements))} "
            f"extra={sorted(set(statements) - expected)}")
    for task, text in statements.items():
        if not text or not text.endswith("."):
            raise SystemExit(f"{task}: statement missing terminal period")
    document = {
        "schema_version": "e4-task-statements-v1",
        "source": "exp4-interface-architecture/tasks/TASK-CARDS.md",
        "rule": ("exact sentence(s) from each card's Statement block; "
                 "identical across arms"),
        "statements": dict(sorted(statements.items())),
    }
    output = base / "TASK-STATEMENTS.json"
    output.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(json.dumps({task: text for task, text in sorted(statements.items())},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
