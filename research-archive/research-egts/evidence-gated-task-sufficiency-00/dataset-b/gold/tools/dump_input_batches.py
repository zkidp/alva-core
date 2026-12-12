#!/usr/bin/env python3
"""Print frozen B-original input candidates in readable batches (no edits)."""

from __future__ import annotations

import json
import sys
from pathlib import Path


sys.stdout.reconfigure(encoding="utf-8")

GOLD = Path(__file__).resolve().parents[1]
MANIFEST = GOLD / "B-ORIGINAL-INPUT-MANIFEST.json"


def main() -> int:
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    end = int(sys.argv[2]) if len(sys.argv) > 2 else start
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    records = manifest["records"]
    for r in records[start - 1 : end]:
        evidence = r["authoritative_evidence"]
        print("=" * 110)
        print(
            f"{r['workload_id']} | {r['domain']} | {r['repository']}#{r['issue_number']} | {r['candidate_id']}"
        )
        print("TITLE:", evidence["title"])
        body = evidence.get("body") or ""
        print("BODY:", body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
