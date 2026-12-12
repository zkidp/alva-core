#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path


STUDY = Path(__file__).resolve().parents[1]
OUTPUT = STUDY / "results" / "MANIFEST.json"


def main() -> int:
    files = []
    for path in sorted(STUDY.rglob("*")):
        if (
            not path.is_file()
            or path == OUTPUT
            or {"__pycache__", ".pytest_cache"}.intersection(path.parts)
        ):
            continue
        files.append(
            {
                "path": path.relative_to(STUDY).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    payload = {
        "schema": "alva.bcm.manifest.v1",
        "files": files,
        "file_count": len(files),
        "aggregate_sha256": hashlib.sha256(
            (json.dumps(files, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        ).hexdigest(),
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
