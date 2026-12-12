"""I1-bound entry point for frozen RR-01 post-closure aggregation."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

import runtime_i1 as i1

HERE = Path(__file__).resolve().parent
sys.modules["runtime"] = i1.BASE
spec = importlib.util.spec_from_file_location("rr01_frozen_finalize", HERE.parent / "finalize.py")
finalizer = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(finalizer)
finalizer.HERE = HERE

if __name__ == "__main__":
    raise SystemExit(finalizer.main())
