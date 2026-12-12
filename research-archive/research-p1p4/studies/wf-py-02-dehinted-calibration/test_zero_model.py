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


RUNNER = load("pycal02_test_runner", HERE / "run_calibration.py")
CONFIG = json.loads((HERE / "CONFIG.json").read_text())
VALIDATION = json.loads((HERE / "DEHINT-VALIDATION.json").read_text())


class DehintedContractTest(unittest.TestCase):
    def test_dehint_validation_passed(self):
        self.assertEqual(VALIDATION["status"], "PASS")
        self.assertEqual(VALIDATION["generation_calls"], 0)
        self.assertTrue(all(VALIDATION["checks"].values()))

    def test_tool_surface_exactly_matches_python_calibration(self):
        self.assertEqual([tool["name"] for tool in RUNNER.BASE.WORKBENCH.tools()],
                         ["revision", "read", "search", "edit", "check", "test", "finish"])

    def test_model_and_budgets_match(self):
        self.assertEqual(CONFIG["model"], "gpt-5.6-luna")
        self.assertEqual(CONFIG["reasoning"], "high")
        self.assertEqual(CONFIG["limits"], {
            "max_generation_requests": 24, "max_tool_calls": 80,
            "total_token_budget": 240000, "max_output_tokens": 8192,
            "max_request_bytes": 131072, "wall_seconds": 1800,
            "request_timeout_seconds": 180,
        })


if __name__ == "__main__":
    unittest.main()
