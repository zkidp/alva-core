"""I2 bindings: I1 runtime plus the missing post-dialogue witness symbol."""

from __future__ import annotations

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
I1 = HERE.parent / "i1-schema-amendment"
sys.path.insert(0, str(I1))
import runtime_i1 as i1  # noqa: E402

BUDGET = i1.BUDGET
CORE_BINARY = i1.CORE_BINARY
Host = i1.Host
REPO = i1.REPO
RR005 = i1.RR005
SchemaRoutingPath = i1.SchemaRoutingPath
canonical = i1.canonical
save_new = i1.save_new
sha_bytes = i1.sha_bytes
tool_definitions = i1.tool_definitions
validate_args = i1.validate_args
witness_holds = i1.BASE.witness_holds
