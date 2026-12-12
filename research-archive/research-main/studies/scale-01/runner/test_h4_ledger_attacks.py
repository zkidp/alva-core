"""Auditor ledger attacks with injected provider callbacks."""
import sqlite3, tempfile, time, unittest
from contextlib import closing
from pathlib import Path
from local_scheduler import Limits, Scheduler, QuotaFault
from study_ledger import CAP, FLASH_INPUT_BOUND, StudyLedger, LedgerHold
MAXOUT = 32768; RES = FLASH_INPUT_BOUND + MAXOUT
class Svc:
    tools = [{"type": "function", "function": {"name": "finish", "parameters": {}}}]
    def __init__(s): s.records = []
    tokenize = staticmethod(lambda t: list(t))
    def call(s, n, a): s.records.append({}); return {"content": "{}", "status": "FINISHED", "terminal": True}
    def receipt(s): return {}
    def close(s): pass
ENTRIES = [{"arm": "T0", "task": "t", "size": "S1", "repeat": i} for i in range(3)]
def ok(total=100): return {"model": "deepseek-flash", "usage": {"total_tokens": total},
                           "choices": [{"message": {"role": "assistant", "content": "x"}, "finish_reason": "stop"}]}
class LedgerAdmissionAttackTests(unittest.TestCase):
    def setUp(s):
        s.d = tempfile.TemporaryDirectory(); s.p = Path(s.d.name) / "l.db"; s.L = StudyLedger.initialize(s.p, "id")
    def tearDown(s): s.d.cleanup()
    def rows(s):
        with closing(sqlite3.connect(s.p)) as db: return db.execute("SELECT reserved,status,total FROM attempts").fetchall()
    def run_(s, transport, ledger=True):
        return Scheduler().run(ENTRIES, lambda e: Svc(), transport, {"T0": "sys"}, {"t": "task"}, Limits(5, 10**7, 60),
                               {"model": "deepseek-flash"}, ledger=s.L if ledger else None, reservation=RES, stage="WP6", registration="f")
    def test_every_post_has_outstanding_reservation_of_bound(s):
        seen = []
        def tx(payload, timeout):
            seen.append(s.rows()[-1]); return ok()
        recs = s.run_(tx)
        s.assertEqual(len(seen), 3); s.assertTrue(all(r == (RES, "reserved", None) for r in seen))
        s.assertEqual(s.L.available(), CAP - 300)
    def test_unknown_usage_stops_and_survives_reopen(s):
        n = []
        def tx(p, t): n.append(1); return {"model": "deepseek-flash", "choices": [{"message": {}, "finish_reason": "stop"}]}
        recs = s.run_(tx); s.assertEqual(len(n), 1); s.assertEqual(recs[0]["status"], "UNKNOWN"); s.assertEqual(len(recs), 1)
        with s.assertRaises(LedgerHold): StudyLedger(s.p, "id")
    def test_unconfirmed_timeout_single_post_and_hold(s):
        n = []
        def tx(p, t): n.append(1); time.sleep(1.5); return ok()
        recs = Scheduler().run(ENTRIES, lambda e: Svc(), tx, {"T0": "s"}, {"t": "x"}, Limits(5, 10**7, 1), {"model": "deepseek-flash"},
                               ledger=s.L, reservation=RES, stage="WP6", registration="f")
        time.sleep(1); s.assertEqual(len(n), 1); s.assertEqual(len(recs), 1); s.assertEqual(s.rows()[0][1], "unknown")
        with s.assertRaises(LedgerHold): s.L.available()
    def test_crash_after_reserve_blocks_reopen(s):
        s.L.reserve("WP6", "f", "h", RES)   # process dies before POST/settle
        n = []
        with s.assertRaises(LedgerHold): StudyLedger(s.p, "id")
        recs = s.run_(lambda p, t: n.append(1) or ok()); s.assertEqual(n, []); s.assertEqual(recs[0]["status"], "UNKNOWN")
    def test_cap_boundary_no_post(s):
        a = s.L.reserve("H7", "f", "h", CAP); s.L.settle(a, "r", {"total": CAP - RES + 1})
        n = []; recs = s.run_(lambda p, t: n.append(1) or ok())
        s.assertEqual(n, []); s.assertEqual(recs[0]["status"], "NOT_RUN"); s.assertEqual(len(recs), 1)
    def test_cap_exact_fit_allows_one(s):
        a = s.L.reserve("H7", "f", "h", CAP); s.L.settle(a, "r", {"total": CAP - RES})
        n = []; recs = s.run_(lambda p, t: n.append(1) or ok(RES))
        s.assertEqual(len(n), 1); s.assertEqual(s.L.available(), 0); s.assertEqual(recs[1]["status"], "NOT_RUN")
    def test_overrun_holds(s):
        recs = s.run_(lambda p, t: ok(RES + 1)); s.assertEqual(len(recs), 1)
        with s.assertRaises(LedgerHold): s.L.available()
    def test_failed_request_with_usage_is_charged_then_stops(s):
        def tx(p, t):
            e = QuotaFault("PROVIDER_QUOTA_HTTP_429"); e.usage = {"total": 77}; e.response_sha256 = "x"; raise e
        recs = s.run_(tx); s.assertEqual(s.L.available(), CAP - 77); s.assertEqual(len(recs), 1)
    def test_reservation_none_rejected_before_post(s):
        n = []
        recs = Scheduler().run(ENTRIES, lambda e: Svc(), lambda p, t: n.append(1) or ok(), {"T0": "s"}, {"t": "x"},
                               Limits(5, 10**7, 60), {"model": "deepseek-flash"}, ledger=s.L, reservation=None, stage="WP6", registration="f")
        s.assertEqual(n, [])

    def test_http_transport_without_ledger_rejected_before_post(s):
        class LiveTransport:
            requires_ledger = True

            def __call__(self, payload, timeout):
                raise AssertionError("Transport called without a ledger")

        with s.assertRaisesRegex(LedgerHold, "PROVIDER_TRANSPORT_REQUIRES_RESERVATION_LEDGER"):
            s.run_(LiveTransport(), ledger=False)
        s.assertEqual(s.rows(), [])
