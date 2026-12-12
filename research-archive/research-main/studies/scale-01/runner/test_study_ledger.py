"""Offline tests for durable budget admission and scheduler integration."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from local_scheduler import Limits, Scheduler
from study_ledger import BudgetExhausted, CAP, LedgerHold, StudyLedger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "ledger.db"
        self.ledger = StudyLedger.initialize(self.path, "test")

    def test_cross_phase_no_reset_and_admission_before_post(self):
        attempt = self.ledger.reserve("WP6", "f", "h", CAP)
        self.ledger.settle(attempt, "r", {"total": CAP - 10, "cached_input": 30})
        reopened = StudyLedger(self.path, "test")
        self.assertEqual(reopened.available(), 10)
        with self.assertRaises(BudgetExhausted):
            reopened.reserve("WP7", "f2", "h2", 11)
        with self.assertRaises(FileExistsError):
            StudyLedger.initialize(self.path, "test")
        with self.assertRaises(LedgerHold):
            StudyLedger(self.path, "different")

    def test_crash_pending_unknown_and_overrun_are_durable(self):
        for i, usage in enumerate((None, {"total": None}, {"total": 11})):
            path = self.path.with_name(f"fault-{i}.db")
            ledger = StudyLedger.initialize(path, "test")
            attempt = ledger.reserve("WP6", "f", "h", 10)
            with self.assertRaisesRegex(LedgerHold, "UNRESOLVED"):
                StudyLedger(path, "test")
            if i:
                with self.assertRaises(LedgerHold):
                    ledger.settle(attempt, "response", usage)
            with self.assertRaisesRegex(LedgerHold, "UNRESOLVED"):
                StudyLedger(path, "test")

    def scheduler(self, send, bound):
        class Service:
            tools = []
            tokenize = list
            def receipt(self):
                return {}
            def close(self):
                pass
        return Scheduler().run([{"arm": "N", "task": "toy"}] * 2, lambda _: Service(), send,
            {"N": "fixture"}, {"toy": "task"}, Limits(3, 100, 5), {"model": "fixture"},
            ledger=self.ledger, stage="WP6", registration="synthetic", reservation=bound)

    def test_scheduler_never_posts_on_insufficient_reserve(self):
        spent = self.ledger.reserve("WP6", "f", "h", 20)
        self.ledger.settle(spent, "r", {"total": 20})
        rows = self.scheduler(lambda *_: self.fail("unexpected POST"), CAP)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "NOT_RUN")
        self.assertEqual(rows[0]["http_requests"], 0)

    def test_failed_response_with_reported_usage_is_charged_before_hold(self):
        rows = self.scheduler(lambda *_: {"error": "fixture", "usage": {"total_tokens": 9}}, 10)
        self.assertEqual([row["status"] for row in rows], ["UNKNOWN"])
        self.assertEqual(self.ledger.available(), CAP - 9)

    def test_malformed_usage_preserves_request_and_response_identity(self):
        rows = self.scheduler(lambda *_: {"usage": {}}, 10)
        self.assertEqual([row["status"] for row in rows], ["UNKNOWN"])
        with closing(sqlite3.connect(self.path)) as db:
            request, response, total, status = db.execute(
                "SELECT request_hash,response_hash,total,status FROM attempts").fetchone()
        self.assertEqual((len(request), len(response), total, status), (64, 64, None, "unknown"))
