"""I2 slot runner: the sole repair binds the missing terminalization symbol."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import runtime_i2 as i2

HERE = Path(__file__).resolve().parent
sys.modules["runtime_i1"] = i2.i1
spec = importlib.util.spec_from_file_location("rr01_i1_run_slot", HERE.parent / "i1-schema-amendment" / "run_slot.py")
entry = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(entry)
entry.runner.HERE = HERE
entry.runner.RR005 = i2.SchemaRoutingPath(i2.RR005)
entry.runner.witness_holds = i2.witness_holds

if __name__ == "__main__":
    raise SystemExit(entry.runner.main())
