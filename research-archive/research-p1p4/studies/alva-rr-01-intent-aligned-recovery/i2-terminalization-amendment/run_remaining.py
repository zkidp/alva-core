"""Run only frozen RR-01 schedule slots 002-048, exposing health only."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

from runtime_i2 import HERE


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--credential-file", type=Path, required=True)
    args = parser.parse_args()
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    if not args.private_root.is_dir() or not (args.private_root / "slot-001" / "summary.json").is_file():
        raise RuntimeError("SALVAGED_SLOT_001_NOT_PRESENT")
    health = [{"slot": 1, "terminal": True, "infra_valid": True, "archive_complete": True, "hash_consistent": True, "salvaged": True}]
    for slot in schedule[1:]:
        command = [sys.executable, str(HERE / "run_slot.py"), "--slot", str(slot["slot"]), "--private-root", str(args.private_root), "--credential-file", str(args.credential_file)]
        result = subprocess.run(command, capture_output=True, text=True)
        try:
            event = json.loads(result.stdout.strip().splitlines()[-1])
        except Exception:
            event = {"slot": slot["slot"], "terminal": False, "infra_valid": False, "archive_complete": False, "hash_consistent": False}
        health.append(event)
        print(json.dumps(event), flush=True)
        if result.returncode != 0 or not event.get("infra_valid"):
            (args.private_root / "RUN-HEALTH.json").write_text(json.dumps({"status": "INFRASTRUCTURE_HOLD_I3", "events": health}, indent=2) + "\n", encoding="utf-8")
            return 2
    (args.private_root / "RUN-HEALTH.json").write_text(json.dumps({"status": "ALL_TERMINAL", "events": health}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ALL_48_TERMINAL", "slots": 48}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
