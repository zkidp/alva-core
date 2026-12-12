"""Exact reuse of the frozen CL-MECH-02 immediate-check implementation."""
import importlib.util
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "cl-mech-02-immediate-post-edit-check" / "post_edit_check.py"
SPEC = importlib.util.spec_from_file_location("clmech03_frozen_post_edit_check", SOURCE)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

diagnostic_bytes = MODULE.diagnostic_bytes
execute = MODULE.execute
