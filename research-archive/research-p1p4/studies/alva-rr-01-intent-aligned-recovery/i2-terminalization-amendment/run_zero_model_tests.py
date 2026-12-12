"""Run and record I2 terminalization tests without provider access."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def main() -> int:
    result = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_terminalization_i2.py"], cwd=HERE, capture_output=True, text=True)
    record = {"schema": "alva.rr01.i2.zero-model-terminalization-tests.v1", "status": "PASS" if result.returncode == 0 else "FAIL", "covered_terminal_classes": ["MODEL_FINISHED", "MODEL_STOP", "REQUEST_CAP", "TOOL_CAP", "WALL_CAP", "CONFLICT_TAIL_STOP", "provider-independent ordinary failure"], "synthetic_archived_trajectory_replay": "PASS" if result.returncode == 0 else "FAIL", "provider_generation_calls": 0, "input_token_calls": 0, "test_count": 2, "stdout": result.stdout, "stderr": result.stderr}
    (HERE / "ZERO-MODEL-TERMINALIZATION-TESTS.json").write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": record["status"], "tests": 2, "generation_calls": 0}))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
