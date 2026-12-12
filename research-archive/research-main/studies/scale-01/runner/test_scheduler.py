"""Synthetic turns only: never opens a provider client or uses credentials."""
import json
from pathlib import Path
import tempfile
import unittest

from scheduler import Journal, Limits, WaveHold, run_slot, run_wave
from tool_service import schemas, validate


def response(actions=(), total=20, status="completed"):
    return {"status": status, "model": "synthetic-not-a-model-run", "id": "synthetic",
            "message": {"role": "assistant", "content": None, "tool_calls": list(actions)},
            "usage": {"input_tokens": total - 2, "output_tokens": 2, "total_tokens": total,
                      "cached_input_tokens": total - 2, "reasoning_output_tokens": 1}}


def action(identity="a", name="read", arguments=None):
    return {"id": identity, "type": "function", "function": {
        "name": name, "arguments": json.dumps(arguments or {})}}


class Service:
    tools = []
    finished = False
    last_conflict = False
    def __init__(self, *, conflict=False, error=False):
        self.names = []
        self.conflict = conflict
        self.error = error
        self.closed = False
    def call(self, name, arguments):
        self.names.append(name)
        if self.error:
            raise RuntimeError("unexpected synthetic adapter exception")
        self.last_conflict = self.conflict
        self.finished = name == "finish"
        return 'code r1\nSTALE is ordinary source text'  # source text is not a conflict
    def close(self):
        self.closed = True


class SchedulerTests(unittest.TestCase):
    def limits(self, **changes):
        values = dict(requests=2, tools=5, tokens=30, wall_seconds=5,
                      output_tokens=16, request_bytes=20000)
        values.update(changes)
        return Limits(**values)

    def run_one(self, replies, service=None, limits=None, **options):
        service = service or Service()
        requests = []
        def provider(req):
            requests.append(req)
            result = replies[len(requests)-1]
            if isinstance(result, Exception):
                raise result
            return result
        with tempfile.TemporaryDirectory() as tmp:
            journal = Journal(Path(tmp) / "slot")
            try:
                result = run_slot(provider, service, {"messages": []}, journal,
                                  limits or self.limits(), **options)
                events = [json.loads(line) for line in (journal.root / "events.jsonl").read_text().splitlines()]
            finally:
                journal.close()
        return result, service, requests, events

    def test_response_over_threshold_still_drains_no_next_request(self):
        result, service, requests, _ = self.run_one([response([action(), action("b")], total=40)])
        self.assertEqual(service.names, ["read", "read"])
        self.assertEqual(len(requests), 1)
        self.assertEqual(result["usage"]["total_tokens"], 40)  # no cached subtraction

    def test_incomplete_never_dispatches(self):
        result, service, _, _ = self.run_one([response([action()], status="incomplete")])
        self.assertEqual(service.names, [])
        self.assertEqual(result["stop_reason"], "INCOMPLETE_RESPONSE_NO_DISPATCH")

    def test_request_limit_keeps_returned_action_but_no_next_request(self):
        result, service, requests, _ = self.run_one([response([action()])], limits=self.limits(requests=1))
        self.assertEqual(service.names, ['read'])
        self.assertEqual(len(requests), 1)
        self.assertEqual(result['stop_reason'], 'REQUEST_OR_TOKEN_OBSERVATION')

    def test_byte_cap_rejects_before_any_submission(self):
        result, service, requests, _ = self.run_one([], limits=self.limits(request_bytes=1))
        self.assertEqual(requests, [])
        self.assertEqual(service.names, [])
        self.assertEqual(result['stop_reason'], 'REQUEST_BYTE_LIMIT')

    def test_duplicate_call_id_no_reexecution(self):
        result, service, _, _ = self.run_one([response([action(), action()])])
        self.assertEqual(service.names, ["read"])
        self.assertEqual(result["stop_reason"], "DUPLICATE_CALL_NO_REEXECUTION")

    def test_tool_limit_still_blocks_tail(self):
        limits = Limits(2, 1, 30, 5, 16, 20000)
        result, service, _, _ = self.run_one([response([action(), action("b")])], limits=limits)
        self.assertEqual(service.names, ["read"])
        self.assertEqual(result["stop_reason"], "TOOL_LIMIT_ACTION_WITHHELD")

    def test_finish_and_conflict_stop_old_tail(self):
        result, service, _, _ = self.run_one([response([action(name="finish"), action("b")])])
        self.assertEqual(service.names, ["finish"])
        result, service, _, _ = self.run_one([response([action(), action("b")], total=40)], Service(conflict=True))
        self.assertEqual(service.names, ["read"])

    def test_second_request_receives_exact_prior_tool_text(self):
        result, service, requests, _ = self.run_one([response([action()]), response()])
        self.assertIn("STALE is ordinary source text", requests[1]["messages"][-1]["content"])
        self.assertFalse(requests[0]["parallel_tool_calls"])

    def test_conflict_continuation_acknowledges_tail_without_dispatch(self):
        _, service, requests, events = self.run_one(
            [response([action(), action("b")]), response()], Service(conflict=True))
        self.assertEqual(service.names, ["read"])
        withheld = requests[1]["messages"][-1]
        self.assertEqual(withheld["tool_call_id"], "b")
        self.assertEqual(json.loads(withheld["content"])["status"], "WITHHELD")
        self.assertTrue(any(event["event"] == "action_withheld" for event in events))

    def test_missing_usage_is_unknown_not_zero(self):
        bad = response([action()]); bad.pop("usage")
        with self.assertRaisesRegex(WaveHold, "USAGE_UNKNOWN"):
            self.run_one([bad])

    def test_failed_provider_terminal_is_common_hold_even_with_usage(self):
        with self.assertRaisesRegex(WaveHold, 'PROVIDER_FAILED_OR_UNKNOWN_TERMINAL'):
            self.run_one([response([action()], status='failed')])

    def test_cancel_and_wall_do_not_dispatch(self):
        result, service, requests, _ = self.run_one([], cancelled=lambda: True)
        self.assertEqual(requests, [])
        ticks = iter([0, 0, 6, 6])
        result, service, _, _ = self.run_one([response([action()])], clock=lambda: next(ticks))
        self.assertEqual(service.names, [])

    def test_transport_failure_no_retry_and_stops_wave(self):
        started = []
        service = Service()
        with tempfile.TemporaryDirectory() as tmp:
            def make(row):
                started.append(row["id"]); return service
            def provider(_):
                raise OSError("synthetic network failure")
            rows = run_wave([{"id": "one"}, {"id": "two"}], Path(tmp)/"wave", make,
                            provider, lambda row: {"messages": []}, self.limits())
            self.assertEqual(started, ["one"])
            self.assertEqual(rows[0]["stop_reason"], "GLOBAL_INFRASTRUCTURE_HOLD")
            self.assertTrue(service.closed)
            with self.assertRaises(FileExistsError):
                Journal(Path(tmp)/"wave"/"one")

    def test_internal_error_no_blind_retry(self):
        with self.assertRaisesRegex(WaveHold, "HOST_FAILURE_NO_BLIND_RETRY"):
            self.run_one([response([action()])], Service(error=True))

    def test_actual_schemas_reject_ordinary_malformed_arguments(self):
        for arm in ("T0", "T1", "N"):
            actual = {t["function"]["name"]:t["function"]["parameters"] for t in schemas(arm)}
            for args in (None, [], {"unexpected": 1}):
                with self.assertRaises(ValueError):
                    validate(args, actual["revision"])
            if arm != "N":
                with self.assertRaisesRegex(ValueError, "MISSING_REQUIRED"):
                    validate({"path": "a"}, actual["read"])
                with self.assertRaises(ValueError):
                    validate({"path": "a", "start": True, "count": 1}, actual["read"])


if __name__ == "__main__":
    unittest.main()
