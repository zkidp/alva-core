"""Synthetic HTTP wire fixtures and runner fault injection."""
from base64 import b64decode
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from deepseek_http import CONFIG, DeepSeekHTTP, WaveHold
from scheduler import Limits, digest, run_wave
from test_scheduler import Service, action


def completion(reason, calls=()):
    return {"id": "local", "model": CONFIG["model"], "choices": [{"finish_reason": reason,
             "message": {"role": "assistant", "content": "", "reasoning_content": "opaque",
                         "tool_calls": list(calls)}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120,
                      "prompt_cache_hit_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 7}}}


class WireTests(unittest.TestCase):
    def wave(self, replies):
        posts, started, services, unmatched = [], [], [], list(replies)

        class Connection:
            def __init__(self, host, timeout):
                self.host = host
                self.timeout = timeout

            def request(self, method, path, body, headers):
                posts.append((self.host, method, path, body, headers))

            def getresponse(self):
                status, payload = unmatched.pop(0)
                if isinstance(payload, Exception):
                    raise payload
                class Response:
                    def read(self, _):
                        return json.dumps(payload).encode()
                response = Response()
                response.status = status
                return response

            def close(self):
                pass

        def make(row):
            started.append(row["id"])
            service = Service()
            services.append(service)
            return service

        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"DEEPSEEK_API_KEY": "fixture-key"}):
            provider = DeepSeekHTTP(connection=Connection)
            root = Path(tmp) / "wave"
            rows = run_wave([{"id": "one"}, {"id": "two"}], root, make, provider,
                            lambda _: {**CONFIG, "messages": [{"role": "system", "content": "fixture"}]},
                            Limits(2, 8, 1000, 15, 512, 20000), count_tokens=len)
            events = [json.loads(line) for line in (root / "one" / "events.jsonl").read_text().splitlines()]
        return rows, posts, started, services, events

    def test_wire_reasoning_tool_reply_and_usage(self):
        cases = [(200, completion("tool_calls", [action()])), (200, completion("stop")),
                 (200, completion("stop"))]
        rows, posts, started, services, events = self.wave(cases)
        self.assertEqual(started, ["one", "two"])
        self.assertEqual(services[0].names, ["read"])
        self.assertEqual(rows[0]["usage"], {"input_tokens": 200, "output_tokens": 40, "total_tokens": 240,
                                            "cached_input_tokens": 60, "reasoning_output_tokens": 14})
        self.assertEqual(posts[0][:3], ("api.deepseek.com", "POST", "/chat/completions"))
        sent = json.loads(posts[1][3])
        self.assertNotIn("parallel_tool_calls", sent)
        self.assertEqual(sent["messages"][-2]["reasoning_content"], "opaque")
        self.assertEqual(sent["messages"][-1]["tool_call_id"], "a")
        sent_event = next(row for row in events if row["event"] == "provider_attempt")
        self.assertEqual(sent_event["request_sha256"], digest(posts[0][3]))
        raw = next(row for row in events if row["event"] == "provider_http_response")
        self.assertEqual(raw["sha256"], digest(b64decode(raw["bytes_base64"])))
        self.assertNotIn("fixture-key", json.dumps(events))
        self.assertIn("local_tool_reply_tokens", rows[0])

    def test_quota_and_timeout_hold_the_entire_wave(self):
        for case, expected in (((429, {"error": "quota"}), "DEEPSEEK_HTTP_429"),
                               ((None, TimeoutError()), "DEEPSEEK_TRANSPORT_OUTCOME_UNKNOWN_TimeoutError")):
            with self.subTest(reason=expected):
                rows, posts, started, services, events = self.wave([case])
                self.assertEqual(started, ["one"])
                self.assertEqual(len(posts), 1)
                self.assertTrue(services[0].closed)
                self.assertEqual(rows[0]["stop_reason"], "GLOBAL_INFRASTRUCTURE_HOLD")
                self.assertIn(expected, [row["reason"] for row in events if row["event"] == "provider_hold"])

    def test_deadline_leaves_provider_outcome_unconfirmed(self):
        pending = threading.Event()
        class Blocked:
            def __init__(self, host, timeout):
                pass
            def request(self, *args):
                pending.wait()
                raise OSError()
            def close(self):
                pass
        with patch.dict(os.environ, {"DEEPSEEK_API_KEY": "fixture-key"}):
            provider = DeepSeekHTTP(timeout=0.02, connection=Blocked)
            try:
                with self.assertRaisesRegex(WaveHold, "TERMINATION_UNCONFIRMED"):
                    provider.perform(b"{}", 1, lambda *args, **kwargs: None)
            finally:
                pending.set()

    def test_incomplete_charges_usage_without_dispatch(self):
        rows, _, _, services, _ = self.wave([(200, completion("length", [action()])), (200, completion("stop"))])
        self.assertEqual(services[0].names, [])
        self.assertEqual(rows[0]["usage"]["total_tokens"], 120)
        self.assertEqual(rows[0]["stop_reason"], "INCOMPLETE_RESPONSE_NO_DISPATCH")
