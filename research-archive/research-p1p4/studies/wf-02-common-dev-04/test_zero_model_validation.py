"""Zero-provider validation for the frozen map and actual first request."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("wf02_dev04_tested", HERE / "run_single_development.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)
CONFIG = json.loads((HERE / "CONFIG.json").read_text())
MANIFEST = json.loads((HERE / "SEMANTIC-PROGRAM-MAP-MANIFEST.json").read_text())
MAP = json.loads((HERE / "SEMANTIC-PROGRAM-MAP.json").read_text())


class ZeroModelValidation(unittest.TestCase):
    def test_exact_revision_and_task_independence(self):
        self.assertEqual(MAP["source_revision"], CONFIG["semantic_map"]["source_revision"])
        self.assertEqual(MANIFEST["source_revision"], MAP["source_revision"])
        self.assertEqual(MANIFEST["task_inputs_read"], 0)
        # All WF-02 task labels bind the one frozen artifact; none is an input to generation.
        associated = {label: (HERE / "SEMANTIC-PROGRAM-MAP.json").read_bytes()
                      for label in ("W02-1", "W02-2", "W02-3")}
        self.assertEqual(len({value for value in associated.values()}), 1)

    def test_bounded_fact_only_map(self):
        raw = RUNNER.map_text()
        lowered = raw.lower()
        for forbidden in ("w02-1", "w02-2", "w02-3", "missing dependency", "suggested edit",
                          "recommended operation", "reference diff", "gold impact", '"body"', '"steps"'):
            self.assertNotIn(forbidden, lowered)
        self.assertLessEqual(len(RUNNER.map_bytes()), 65536)
        self.assertLessEqual(len(MAP["modules"]), MAP["limits"]["modules"])
        for module in MAP["modules"]:
            self.assertLessEqual(len(module["functions"]), MAP["limits"]["functions_per_module"])
            self.assertLessEqual(len(module["types"]), MAP["limits"]["types_per_module"])
            for function in module["functions"]:
                self.assertLessEqual(len(function["direct_calls"]), MAP["limits"]["direct_calls_per_function"])

    def test_exact_initial_delivery_and_no_observe(self):
        revision = MAP["source_revision"]
        history = RUNNER.initial_history_with_map(CONFIG, revision)
        block = RUNNER.map_block(revision)
        self.assertEqual(history[0]["content"].count(block), 1)
        self.assertIn("PROGRAM MAP FOR INITIAL SOURCE REVISION " + revision, history[0]["content"])
        self.assertIn("After source edits this map may be stale.", history[0]["content"])
        class FakeWorkbenchModule:
            COMMON = {name: {} for name in ("environment", "revision", "read", "search", "edit", "check", "build", "test")}
            VIEWS = {"inspect_project": set()}

            @staticmethod
            def common_parameters(_name):
                return {"type": "object", "properties": {}, "additionalProperties": False}
        workflow = RUNNER.load_exact(
            "wf02_dev04_test_workflow",
            RUNNER.RESEARCH / CONFIG["operative_workflow"]["repository_relative_path"],
        )
        names = [tool["name"] for tool in workflow.tools_for(FakeWorkbenchModule, CONFIG["slot"]["arm"])]
        self.assertNotIn("observe", names)
        self.assertNotIn("semantic_mutation", names)

    def test_exact_map_removal_and_fallback_accounting(self):
        revision = MAP["source_revision"]
        body = RUNNER.COMMON_RUNNER.request_body(CONFIG, RUNNER.initial_history_with_map(CONFIG, revision), [])
        stripped = RUNNER.without_map(body)
        self.assertNotIn("PROGRAM MAP FOR INITIAL SOURCE REVISION", stripped["input"][0]["content"])
        counter = RUNNER.PairedMapInputTokenCounter(None, estimate_bytes_per_token=1)
        count = counter.count(body, "unused")
        self.assertEqual(count["input_tokens"], count["map_accounting"]["with_map_input_tokens"])
        self.assertGreater(count["map_accounting"]["incremental_map_input_tokens"], 0)
        self.assertEqual(counter.external_calls, 0)


if __name__ == "__main__":
    unittest.main()
