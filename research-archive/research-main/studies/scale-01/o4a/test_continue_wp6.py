import io
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from continue_wp6 import (FREEZE, INPUT_LIMIT, INTERRUPTED, RESERVATION,
                          PinnedTransport, charge, ledger_adapter, sha)
from study_ledger import BudgetExhausted, LedgerHold, StudyLedger


class ContinuationTest(unittest.TestCase):
    def test_peak_charge_and_missing_partition(self):
        self.assertEqual(charge({"input": 1000, "cached_input": 900, "output": 25, "total": 1025}),
                         (43_600, False))
        self.assertEqual(charge({"total": 1025}), (RESERVATION, False))
        self.assertEqual(charge({"input": INPUT_LIMIT + 1}), (RESERVATION, True))

    def test_refusal_is_before_any_new_token_row(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ledger.db"
            StudyLedger.initialize(path, "study")
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("INSERT INTO attempts VALUES (?,?,?,?,?,?,?,NULL,NULL)", INTERRUPTED[:-1])
                db.execute("CREATE TABLE o4a_debit (attempt,token_debit,ceiling)")
                db.execute("INSERT INTO o4a_debit VALUES (412,?,?)", (INTERRUPTED[4], RESERVATION))
                db.execute("CREATE TABLE o4a_money (attempt,reserved,settled)")
            adapter = ledger_adapter(StudyLedger, BudgetExhausted, LedgerHold)(path, "study")
            first = adapter.reserve("WP6", FREEZE, "first", INTERRUPTED[4])
            adapter.settle(first, "hash", {"total": 100})
            with self.assertRaisesRegex(BudgetExhausted, "O4A_CNY_CAP_INSUFFICIENT"):
                adapter.reserve("WP6", FREEZE, "second", INTERRUPTED[4])
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT id,status,total FROM attempts").fetchall(),
                                 [(412, "unknown", None), (413, "settled", 100)])

    def test_wrong_first_hash_cannot_reach_transport(self):
        class Transport:
            receipts = []

            def __call__(self, payload, timeout):
                raise AssertionError("unexpected POST")

        with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as log:
            transport = PinnedTransport(Transport(), lambda _: b"changed", [sha(b"frozen")], log)
            with self.assertRaisesRegex(ValueError, "O4A_FIRST_REQUEST_MISMATCH"):
                transport({"messages": [1, 2]}, 1)
