import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


WORKBENCH = load("wfpy_test_workbench", HERE / "python_workbench.py")
RUNNER = load("wfpy_test_runner", HERE / "run_calibration.py")
CONFIG = json.loads((HERE / "CONFIG.json").read_text())
QUALIFICATION = json.loads((HERE / "QUALIFICATION.json").read_text())


class ZeroModelContractTest(unittest.TestCase):
    def test_tool_surface_is_raw_source_only(self):
        names = [tool["name"] for tool in WORKBENCH.tools()]
        self.assertEqual(names, ["revision", "read", "search", "edit", "check", "test", "finish"])
        forbidden = {"shell", "internet", "observe", "semantic_map", "ledger", "recovery_context"}
        self.assertFalse(forbidden & set(names))

    def test_limits_and_identity_are_frozen(self):
        self.assertEqual(CONFIG["slot"]["id"], "PY-CAL-01")
        self.assertEqual(CONFIG["slot"]["condition"], "RAW_SOURCE")
        self.assertEqual(CONFIG["model"], "gpt-5.6-luna")
        self.assertEqual(CONFIG["reasoning"], "high")
        self.assertEqual(CONFIG["limits"], {
            "max_generation_requests": 24, "max_tool_calls": 80,
            "total_token_budget": 240000, "max_output_tokens": 8192,
            "max_request_bytes": 131072, "wall_seconds": 1800,
            "request_timeout_seconds": 180,
        })

    def test_qualification_passed_without_generation(self):
        self.assertEqual(QUALIFICATION["status"], "PASS")
        self.assertEqual(QUALIFICATION["generation_calls"], 0)
        self.assertTrue(all(QUALIFICATION["checks"].values()))

    def test_incomplete_response_never_dispatches(self):
        calls = []
        result = RUNNER.DRAIN.drain_completed_response(
            {"status": "incomplete", "output": [{"type": "function_call", "call_id": "x",
                                                   "name": "read", "arguments": "{}"}]},
            lambda name, args: calls.append((name, args)), set())
        self.assertEqual(calls, [])
        self.assertEqual(result["stop"], "MODEL_RESPONSE_INCOMPLETE")


if __name__ == "__main__":
    unittest.main()
