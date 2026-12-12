from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BASE = _load("eff01_base_runtime", HERE.parent / "alva-next-01-constrained-edit-discovery" / "calibration_runtime.py")
ADAPTER = _load("eff01_live_adapter", HERE / "live_change_signature_adapter.py")


TOOL = {
    "type": "function",
    "name": "change_signature",
    "description": "Atomically propagate a required parameter through mechanically affected Python signatures and calls at an exact source revision.",
    "parameters": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "base_revision": {"type": "string"},
            "target_entity": {"type": "string"},
            "new_parameter_name": {"type": "string"},
            "new_parameter_type": {"type": "string", "enum": ["str", "int", "bool"]},
        },
        "required": ["base_revision", "target_entity", "new_parameter_name", "new_parameter_type"],
    },
    "strict": True,
}


class Host(BASE.Host):
    def __init__(self, baseline, work, public, hidden, regression, arm):
        super().__init__(baseline, work, public, hidden, regression)
        self.arm = arm
        self.operator_records = []

    def tools(self):
        tools = super().tools()
        if self.arm == "S1":
            tools.append(TOOL)
        return tools

    def dispatch(self, name, arguments):
        if name != "change_signature":
            return super().dispatch(name, arguments)
        if self.arm != "S1":
            return {"ok": False, "error": {"code": "TOOL_NOT_ALLOWED"}}
        result = ADAPTER.apply_change_signature(
            self.root,
            arguments["base_revision"],
            arguments["target_entity"],
            arguments["new_parameter_name"],
            arguments["new_parameter_type"],
        )
        if result.get("ok"):
            result["automatic_check"] = self._check()
        self.operator_records.append(result)
        return result

    def final(self):
        result = super().final()
        unresolved = sum(len(row.get("typed_holes", [])) for row in self.operator_records if row.get("ok"))
        result["unresolved_treatment_holes"] = unresolved
        result["final_correct"] = result["final_correct"] and unresolved == 0
        return result

