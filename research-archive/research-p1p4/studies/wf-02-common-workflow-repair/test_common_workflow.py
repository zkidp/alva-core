import importlib.util
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import budget
import workflow
import run_single_development


class FakeResponse:
    def __init__(self, value): self.value = value
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def read(self): return json.dumps(self.value).encode()


class FakeHost:
    def __init__(self): self.calls = []
    def handle(self, request):
        self.calls.append(request)
        return {"ok": True, "result": {"written": request.get("path")}}


class CommonWorkflowTest(unittest.TestCase):
    def test_initial_request_uses_dedicated_synced_prompt(self):
        config = json.loads((HERE / "SINGLE-W02-1-T-CONFIG.json").read_text())
        history = run_single_development.initial_history(config, "revision-1")
        body = run_single_development.request_body(config, history, [{"type": "function", "name": "read"}])
        prompt = body["input"][0]["content"]
        self.assertEqual(config["prompt_path"], "SYSTEM-PROMPT.txt")
        self.assertIn("not a prerequisite for source editing", prompt)
        self.assertNotIn("Before your first edit", prompt)
        self.assertIn("24 generation requests", prompt)
        self.assertIn("80 tool calls", prompt)
        self.assertIn("1,800 seconds", prompt)
        self.assertIn("240,000 cumulative tokens", prompt)
        self.assertIn("8,192 output tokens reserved", prompt)
        self.assertIn("131,072 UTF-8 byte cap", prompt)
        self.assertIn("measured input-token count", prompt)
        self.assertEqual(body["max_output_tokens"], config["limits"]["max_output_tokens"])
        self.assertFalse(any(tool.get("name") == "observe" for tool in body["tools"]))

    def test_token_counter_measured_and_units_separate(self):
        counter = budget.InputTokenCounter("https://example.test/v1/responses/input_tokens",
                                           opener=lambda request, timeout: FakeResponse({"input_tokens": 321}))
        body = {"model": "gpt-test", "input": [{"role": "user", "content": "x"}],
                "tools": [], "max_output_tokens": 100}
        result = counter.count(body, "test-key")
        self.assertEqual(result["input_tokens"], 321)
        self.assertEqual(result["kind"], "MEASURED_API_COUNT")
        self.assertTrue(result["external_call_succeeded"])
        self.assertEqual(counter.external_calls, 1)
        self.assertNotEqual(result["responses_request_utf8_bytes"], result["input_tokens"])

    def test_unsupported_counter_estimate_is_explicit(self):
        counter = budget.InputTokenCounter(None, estimate_bytes_per_token=3)
        result = counter.count({"model": "gpt-test", "input": "abc"}, "unused")
        self.assertEqual(result["kind"], "ESTIMATED_NOT_MEASURED")
        self.assertFalse(result["external_call_attempted"])
        self.assertIn("not model tokenization", result["limitations"])

    def test_admission_separates_bytes_tokens_total_and_output(self):
        allowed = budget.request_admission(1000, 200, 500, 100, 1000, 800)
        self.assertTrue(allowed["admitted"])
        self.assertEqual(allowed["projected_token_budget_use"], 800)
        denied = budget.request_admission(1001, 200, 500, 101, 1000, 800)
        self.assertEqual(denied["reasons"], ["REQUEST_BYTES_CAP", "TOKEN_ADMISSION_CAP"])

    def test_actual_usage_retains_cached_input_in_total(self):
        usage = run_single_development.provider_usage({"usage": {
            "input_tokens": 100, "output_tokens": 20, "total_tokens": 120,
            "input_tokens_details": {"cached_tokens": 80}}})
        self.assertEqual(usage["total_tokens"], 120)
        self.assertEqual(usage["cached_input_tokens"], 80)
        self.assertEqual(usage["input_tokens"], 100)

    def test_edit_does_not_require_impact(self):
        host, state = FakeHost(), {"impact": None, "edits": 0}
        answer, stop = workflow.execute_call("edit", {"revision": "r", "path": "x.alva",
                                                       "old": "a", "new": "b"}, host, state)
        self.assertTrue(answer["ok"])
        self.assertIsNone(stop)
        self.assertEqual(state["edits"], 1)
        self.assertIsNone(state["impact"])

    def test_completed_actions_drain_after_request_budget_exhaustion(self):
        calls = []
        response = {"status": "completed", "output": [
            {"type": "function_call", "call_id": "c1", "name": "edit", "arguments": "{}"},
            {"type": "function_call", "call_id": "c2", "name": "check", "arguments": "{}"}]}
        result = workflow.drain_completed_response(response, lambda n, a: (calls.append(n) or ({"ok": True}, None)), set())
        self.assertEqual(calls, ["edit", "check"])
        self.assertIsNone(result["stop"])

    def test_incomplete_conflict_duplicate_and_gate_stops(self):
        response = {"status": "incomplete", "output": [
            {"type": "function_call", "call_id": "x", "name": "edit", "arguments": "{}"}]}
        self.assertEqual(workflow.drain_completed_response(response, lambda *_: None, set())["stop"],
                         "MODEL_RESPONSE_INCOMPLETE")
        completed = {**response, "status": "completed"}
        self.assertEqual(workflow.drain_completed_response(completed, lambda *_: None, set(),
                                                           gate=lambda: "TOOL_CAP")["stop"], "TOOL_CAP")
        two = {"status": "completed", "output": [
            {"type": "function_call", "call_id": "a", "name": "edit", "arguments": "{}"},
            {"type": "function_call", "call_id": "b", "name": "check", "arguments": "{}"}]}
        result = workflow.drain_completed_response(two, lambda *_: ({"ok": False}, "CONFLICT_ACTION_TAIL_STOP"), set())
        self.assertEqual(len(result["records"]), 1)
        self.assertEqual(result["stop"], "CONFLICT_ACTION_TAIL_STOP")
        self.assertEqual(workflow.drain_completed_response(completed, lambda *_: None, {"x"})["stop"],
                         "DUPLICATE_OR_MISSING_CALL_ID_HOLD")


if __name__ == "__main__": unittest.main()
