import http.server
import json
from pathlib import Path
import tempfile
import threading
import unittest

from provider_transport import HTTPTransport
from local_scheduler import Limits, QuotaFault, Scheduler, UnconfirmedTimeout
from test_service import ControllerService
from local_tool_service import InfrastructureFault
from study_ledger import CAP, StudyLedger


class LocalProvider(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.calls.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        status, body = self.server.answer
        if getattr(self.server, "release", None) is not None:
            self.server.release.wait(1)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def log_message(self, *args):
        pass


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), LocalProvider)
        self.server.calls = []
        self.server.answer = (200, b"{}")
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.transport = HTTPTransport("http://127.0.0.1:" + str(self.server.server_port) + "/chat/completions", "loopback-test-key")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_constructor_makes_no_request(self):
        self.assertEqual(self.transport.submitted_requests, 0)
        self.assertEqual(self.server.calls, [])

    def test_http_errors_and_malformed_json_never_retry(self):
        for status, body, exception in ((429, b'{"error":"quota"}', QuotaFault),
                                         (500, b'{"error":"server"}', InfrastructureFault),
                                         (200, b'not json', InfrastructureFault)):
            self.server.answer = (status, body)
            before = len(self.server.calls)
            with self.assertRaises(exception):
                self.transport({"model": "loopback"}, 2)
            self.assertEqual(len(self.server.calls), before + 1)
            self.assertEqual(self.transport.receipts[-1]["http_status"], status)

    def test_real_http_quota_stops_scheduler_before_second_slot(self):
        self.server.answer = (429, b'{"error":"quota"}')
        scheduler = Scheduler()
        slots = [{"task": "public", "arm": "T0"}] * 2
        with tempfile.TemporaryDirectory() as temp:
            ledger = StudyLedger.initialize(Path(temp) / "study.db", "offline")
            rows = scheduler.run(slots, lambda entry: ControllerService(), self.transport,
                                 {"T0": "system"}, {"public": "public task"}, Limits(150, 2000000, 2),
                                 {"model": "loopback"}, ledger=ledger, reservation=20, stage="WP6",
                                 registration="fixture")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "UNKNOWN")
        self.assertEqual(rows[0]["http_requests"], 1)
        self.assertEqual(rows[0]["http_receipts"], [{"request_number": 1, "http_status": 429}])
        self.assertEqual(len(self.server.calls), 1)

    def test_success_preserves_all_provider_usage_fields(self):
        response = {"usage": {"prompt_tokens": 20, "prompt_cache_hit_tokens": 4, "completion_tokens": 8,
                              "completion_tokens_details": {"reasoning_tokens": 6}, "total_tokens": 28}}
        self.server.answer = (200, json.dumps(response).encode())
        self.assertEqual(self.transport({"model": "loopback"}, 2), response)
        self.assertEqual(self.transport.submitted_requests, 1)

    def test_http_error_with_reported_usage_charges_shared_ledger(self):
        self.server.answer = (429, b'{"error":"quota","usage":{"total_tokens":9}}')
        with tempfile.TemporaryDirectory() as temp:
            ledger = StudyLedger.initialize(Path(temp) / "study.db", "offline")
            slots = [{"task": "public", "arm": "T0"}] * 2
            rows = Scheduler().run(slots, lambda _: ControllerService(), self.transport,
                {"T0": "system"}, {"public": "task"}, Limits(3, 1000, 2), {"model": "loopback"},
                ledger=ledger, stage="WP6", registration="fixture", reservation=20)
            self.assertEqual(ledger.available(), CAP - 9)
        self.assertEqual(len(self.server.calls), 1)
        self.assertEqual([row["status"] for row in rows], ["UNKNOWN"])
        self.assertEqual(rows[0]["reported_token_total"], 9)
        self.assertEqual(len(rows[0]["requests"][0]["response_sha256"]), 64)

    def test_socket_timeout_is_unconfirmed_and_not_retried(self):
        self.server.release = threading.Event()
        try:
            with self.assertRaises(UnconfirmedTimeout):
                self.transport({"model": "loopback"}, 0.05)
        finally:
            self.server.release.set()
        self.assertEqual(len(self.server.calls), 1)


if __name__ == "__main__":
    unittest.main()
