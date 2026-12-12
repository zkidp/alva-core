"""I1-bound entry point for the frozen RR-01 48-slot scheduler."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import runtime_i1 as i1

HERE = Path(__file__).resolve().parent
sys.modules["runtime"] = i1.BASE
spec = importlib.util.spec_from_file_location("rr01_frozen_run_all", HERE.parent / "run_all.py")
runner = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(runner)
runner.HERE = HERE

if __name__ == "__main__":
    raise SystemExit(runner.main())
