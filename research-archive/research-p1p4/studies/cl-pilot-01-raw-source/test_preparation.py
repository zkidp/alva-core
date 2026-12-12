import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("clpilot_wb_test", HERE / "unified_workbench.py")
workbench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workbench)


class PreparationTests(unittest.TestCase):
    def test_exact_common_surface(self):
        self.assertEqual([item["name"] for item in workbench.tools()],
                         ["revision", "read", "search", "edit", "check", "test", "finish"])

    def test_fixed_six_slot_interleaving(self):
        config = json.loads((HERE / "CONFIG.json").read_text())
        slots = config["execution_order"]
        self.assertEqual(len(slots), 6)
        self.assertEqual([(s["task"], s["language"]) for s in slots], [
            ("W02-1", "ALVA"), ("W02-1", "Python"),
            ("W02-2", "Python"), ("W02-2", "ALVA"),
            ("W02-3", "ALVA"), ("W02-3", "Python")])

    def test_no_extra_information_surfaces(self):
        config = json.loads((HERE / "CONFIG.json").read_text())
        self.assertTrue(config["raw_source_only"])
        self.assertFalse(config["analysis_only_slices_model_visible"])
        forbidden = {"build", "observe", "shell", "ledger", "inspect_project"}
        self.assertFalse(forbidden & set(config["tool_surface"]))


if __name__ == "__main__":
    unittest.main()
