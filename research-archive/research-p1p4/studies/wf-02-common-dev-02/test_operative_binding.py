"""Zero-model operative binding and dispatch validation."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("wf02_common_dev02_runner_test", HERE / "run_single_development.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)
CONFIG = json.loads((HERE / "CONFIG.json").read_text())
CORE = Path(os.environ["WF02_CORE"]).resolve()
BINARY = Path(os.environ["WF02_BINARY"]).resolve()


class BusinessErrorHost:
    def handle(self, request):
        return {"ok": True, "result": {"error": "STALE_SOURCE_REVISION", "value": 7}}


class RaisingHost:
    def handle(self, request):
        raise RuntimeError("binding validation host exception")


class OperativeBindingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow, cls.workflow_path = RUNNER.bind_operative_workflow(CONFIG)
        workbench_path = CORE / "scripts/source_workbench.py"
        spec = importlib.util.spec_from_file_location("source_workbench_dev02_test", workbench_path)
        cls.workbench_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.workbench_module)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wf02-dev02-binding-")
        root = Path(self.temp.name)
        self.project = root / "source"
        self.project.mkdir()
        RUNNER.COMMON_RUNNER.export_source(CORE, self.project, CONFIG["application_commit"])
        self.host = self.workbench_module.Workbench(self.project, BINARY, "T", root / "build")
        self.revision = self.host.snapshot()[0]
        self.state = {"impact": None, "impact_after_edits": None, "edits": 0}

    def tearDown(self):
        self.temp.cleanup()

    def dispatch(self, name, arguments, host=None):
        return RUNNER.COMMON_RUNNER.workflow.execute_call(name, arguments, host or self.host, self.state)

    def test_exact_repair_module_and_execute_call_provenance(self):
        expected = (RUNNER.RESEARCH / CONFIG["operative_workflow"]["repository_relative_path"]).resolve()
        self.assertEqual(self.workflow_path, expected)
        self.assertEqual(RUNNER.sha(expected), CONFIG["operative_workflow"]["sha256"])
        self.assertIs(RUNNER.COMMON_RUNNER.workflow, self.workflow)
        self.assertEqual(Path(self.workflow.execute_call.__code__.co_filename).resolve(), expected)

    def test_search_nonempty_and_empty_lists_deliver(self):
        nonempty, stop = self.dispatch("search", {"revision": self.revision, "text": "run_build"})
        self.assertIsNone(stop)
        self.assertTrue(nonempty["ok"])
        self.assertIsInstance(nonempty["result"], list)
        self.assertGreater(len(nonempty["result"]), 0)
        empty, stop = self.dispatch("search", {"revision": self.revision, "text": "NO_MATCH_942F"})
        self.assertIsNone(stop)
        self.assertEqual(empty["result"], [])

    def test_failed_envelope_business_error_and_adapter_exception(self):
        failed, stop = self.dispatch("read", {"revision": self.revision, "path": "src/main.alva",
                                                "start_line": 1, "line_count": 101})
        self.assertIsNone(stop)
        self.assertFalse(failed["ok"])
        self.assertEqual(self.workflow.explicit_failure_code(failed), "INVALID_READ_RANGE")
        business, stop = self.dispatch("revision", {}, BusinessErrorHost())
        self.assertTrue(business["ok"])
        self.assertIsNone(stop)
        unexpected, stop = self.dispatch("revision", {}, RaisingHost())
        self.assertEqual(stop, "HOST_ADAPTER_EXCEPTION_HOLD")
        self.assertEqual(unexpected["adapter_error"]["code"], "UNEXPECTED_HOST_ADAPTER_EXCEPTION")


if __name__ == "__main__":
    unittest.main()
