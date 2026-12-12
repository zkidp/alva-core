"""I1-bound entry point for the frozen RR-01 slot runner."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import runtime_i1 as i1

HERE = Path(__file__).resolve().parent
sys.modules["runtime"] = i1.BASE
spec = importlib.util.spec_from_file_location("rr01_frozen_run_slot", HERE.parent / "run_slot.py")
runner = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(runner)
runner.HERE = HERE
runner.RR005 = i1.SchemaRoutingPath(i1.RR005)
runner.tool_definitions = i1.tool_definitions
runner.validate_args = i1.validate_args

if __name__ == "__main__":
    raise SystemExit(runner.main())
