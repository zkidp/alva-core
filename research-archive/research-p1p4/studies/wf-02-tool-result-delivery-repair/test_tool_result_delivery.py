"""Real Workbench cross-layer regression for prospective result delivery."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

import workflow


CORE = Path(os.environ["WF02_CORE"]).resolve()
BINARY = Path(os.environ["WF02_BINARY"]).resolve()
APPLICATION = "49baab047cc749b3650404fcebc24f2724e3278e"
COMMON = Path(__file__).resolve().parents[1] / "wf-02-common-workflow-repair"

RUNNER_SPEC = importlib.util.spec_from_file_location("wf02_common_runner", COMMON / "run_single_development.py")
RUNNER = importlib.util.module_from_spec(RUNNER_SPEC)
RUNNER_SPEC.loader.exec_module(RUNNER)

WORKBENCH_SPEC = importlib.util.spec_from_file_location("source_workbench", CORE / "scripts/source_workbench.py")
WORKBENCH = importlib.util.module_from_spec(WORKBENCH_SPEC)
WORKBENCH_SPEC.loader.exec_module(WORKBENCH)


class RaisingHost:
    def handle(self, request):
        raise RuntimeError("synthetic unexpected host failure")


class BusinessErrorHost:
    def __init__(self, real_host):
        self.real_host = real_host

    def handle(self, request):
        actual = self.real_host.handle(request)
        return {**actual, "ok": True, "result": {"error": "STALE_SOURCE_REVISION", "actual": actual["result"]}}


class MalformedHost:
    def handle(self, request):
        return ["not", "an", "envelope"]


class ToolResultDeliveryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wf02-delivery-")
        root = Path(self.temp.name)
        self.project = root / "source"
        self.project.mkdir()
        RUNNER.export_source(CORE, self.project, APPLICATION)
        self.host = WORKBENCH.Workbench(self.project, BINARY, "T", root / "build")
        self.revision = self.host.snapshot()[0]
        self.state = {"impact": None, "impact_after_edits": None, "edits": 0}
        self.seen = set()

    def tearDown(self):
        self.temp.cleanup()

    def round_trip(self, name, arguments, host=None, call_id="call-1", tail=None):
        call = {"type": "function_call", "name": name, "arguments": json.dumps(arguments),
                "call_id": call_id, "status": "completed"}
        response = {"status": "completed", "output": [call, *(tail or [])]}
        dispatch_host = host or self.host
        drained = workflow.drain_completed_response(
            response,
            lambda tool, args: workflow.execute_call(tool, args, dispatch_host, self.state),
            self.seen,
        )
        history = [{"role": "system", "content": "synthetic no-provider regression"}, copy.deepcopy(call)]
        for record in drained["records"]:
            history.append({"type": "function_call_output", "call_id": record["call"]["call_id"],
                            "output": json.dumps(record["response"], ensure_ascii=False)})
        config = {"model": "synthetic-no-provider", "reasoning": "high", "limits": {"max_output_tokens": 8192}}
        next_request = RUNNER.request_body(config, history, workflow.tools_for(WORKBENCH, "T"))
        return drained, next_request

    def test_nonempty_search_list_is_preserved_into_next_request(self):
        drained, request = self.round_trip("search", {"revision": self.revision, "text": "run_build"})
        delivered = drained["records"][0]["response"]
        self.assertTrue(delivered["ok"])
        self.assertIsInstance(delivered["result"], list)
        self.assertGreater(len(delivered["result"]), 0)
        self.assertEqual(json.loads(request["input"][-1]["output"]), delivered)

    def test_empty_search_list_is_preserved_into_next_request(self):
        drained, request = self.round_trip("search", {"revision": self.revision, "text": "NO_SUCH_LITERAL_7BDA"})
        delivered = drained["records"][0]["response"]
        self.assertTrue(delivered["ok"])
        self.assertEqual(delivered["result"], [])
        self.assertEqual(json.loads(request["input"][-1]["output"])["result"], [])

    def test_read_dict_and_structured_range_failure(self):
        drained, request = self.round_trip("read", {"revision": self.revision, "path": "src/main.alva",
                                                     "start_line": 1, "line_count": 10})
        delivered = drained["records"][0]["response"]
        self.assertTrue(delivered["ok"])
        self.assertIsInstance(delivered["result"], dict)
        self.assertIn("actual_range", delivered["result"])
        self.assertEqual(json.loads(request["input"][-1]["output"]), delivered)

        self.seen.clear()
        failed, _ = self.round_trip("read", {"revision": self.revision, "path": "src/main.alva",
                                               "start_line": 1, "line_count": 101})
        envelope = failed["records"][0]["response"]
        self.assertFalse(envelope["ok"])
        self.assertEqual(envelope["result"]["error"], "INVALID_READ_RANGE")
        self.assertEqual(envelope["result"]["legal_range"]["line_count"]["maximum"], 100)
        self.assertIsNone(failed["stop"])

    def test_stale_conflict_stops_old_action_tail(self):
        tail = [{"type": "function_call", "name": "revision", "arguments": "{}",
                 "call_id": "tail", "status": "completed"}]
        drained, _ = self.round_trip("read", {"revision": "stale", "path": "src/main.alva"}, tail=tail)
        self.assertEqual(drained["stop"], "CONFLICT_ACTION_TAIL_STOP")
        self.assertEqual(len(drained["records"]), 1)
        self.assertEqual(drained["records"][0]["response"]["result"]["error"], "STALE_SOURCE_REVISION")

    def test_success_business_error_field_is_not_conflict(self):
        drained, _ = self.round_trip("revision", {}, host=BusinessErrorHost(self.host))
        delivered = drained["records"][0]["response"]
        self.assertTrue(delivered["ok"])
        self.assertEqual(delivered["result"]["error"], "STALE_SOURCE_REVISION")
        self.assertIsNone(drained["stop"])

    def test_unexpected_host_exception_is_separate_adapter_hold(self):
        drained, _ = self.round_trip("revision", {}, host=RaisingHost())
        delivered = drained["records"][0]["response"]
        self.assertEqual(drained["stop"], "HOST_ADAPTER_EXCEPTION_HOLD")
        self.assertEqual(delivered["adapter_error"]["code"], "UNEXPECTED_HOST_ADAPTER_EXCEPTION")
        self.assertEqual(delivered["adapter_error"]["exception_type"], "RuntimeError")
        self.assertNotIn("result", delivered)

        self.seen.clear()
        malformed, _ = self.round_trip("revision", {}, host=MalformedHost())
        self.assertEqual(malformed["stop"], "HOST_ADAPTER_EXCEPTION_HOLD")
        self.assertEqual(malformed["records"][0]["response"]["adapter_error"]["exception_type"], "TypeError")

    def test_completed_only_duplicate_and_external_gate_are_preserved(self):
        called = []
        call = {"type": "function_call", "name": "revision", "arguments": "{}",
                "call_id": "bounded-call", "status": "completed"}
        incomplete = workflow.drain_completed_response(
            {"status": "incomplete", "output": [call]}, lambda *_: called.append(True), set())
        self.assertEqual(incomplete["stop"], "MODEL_RESPONSE_INCOMPLETE")
        self.assertEqual(called, [])
        gated = workflow.drain_completed_response(
            {"status": "completed", "output": [call]}, lambda *_: called.append(True), set(),
            gate=lambda: "WALL_CAP")
        self.assertEqual(gated["stop"], "WALL_CAP")
        self.assertEqual(called, [])
        duplicate = workflow.drain_completed_response(
            {"status": "completed", "output": [call]}, lambda *_: called.append(True), {"bounded-call"})
        self.assertEqual(duplicate["stop"], "DUPLICATE_OR_MISSING_CALL_ID_HOLD")
        self.assertEqual(called, [])


if __name__ == "__main__":
    unittest.main()
