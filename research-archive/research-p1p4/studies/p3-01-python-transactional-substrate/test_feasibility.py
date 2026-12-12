import tempfile
from pathlib import Path
import unittest

from transactional_substrate import SourceStore, python_check


HERE = Path(__file__).resolve().parent


class TransactionFeasibility(unittest.TestCase):
    def make_store(self):
        temp = tempfile.TemporaryDirectory()
        store = SourceStore(Path(temp.name) / "store")
        revision = store.initialize(HERE / "fixture")
        self.addCleanup(temp.cleanup)
        return store, revision

    def test_invalid_staged_state_remains_repairable_and_commits_atomically(self):
        store, base = self.make_store()
        tx = store.begin(base)
        bad = tx.stage_exact_patch("app/mathops.py", "return str(value)", "return str(value")
        self.assertEqual(bad["immediate_transaction_check"]["status"], "FAIL")
        self.assertEqual(store.current_revision, base)
        repaired = tx.stage_exact_patch("app/mathops.py", "return str(value", "return str(value)")
        self.assertEqual(repaired["immediate_transaction_check"]["status"], "PASS")
        second = tx.stage_exact_patch("app/service.py", 'return "total=" + format_total(value)',
                                      'return "invoice-total=" + format_total(value)')
        self.assertEqual(second["staged_edits"], 3)
        self.assertTrue(tx.bounded_diff(8192)["ok"])
        committed = tx.commit()
        self.assertTrue(committed["ok"])
        self.assertNotEqual(store.current_revision, base)
        self.assertIn("invoice-total=", (store.current_source / "app/service.py").read_text())

    def test_bounded_diff_fails_closed_without_truncation(self):
        store, base = self.make_store(); tx = store.begin(base)
        tx.stage_exact_patch("app/service.py", "total=", "a-much-longer-invoice-total=")
        result = tx.bounded_diff(10)
        self.assertEqual(result["error"], "TOO_BROAD")
        self.assertNotIn("diff", result)

    def test_concurrent_commit_rejects_stale_transaction_without_partial_publication(self):
        store, base = self.make_store(); older = store.begin(base); winner = store.begin(base)
        older.stage_exact_patch("app/mathops.py", "return str(value)", "return f'[{value}]'")
        winner.stage_exact_patch("app/service.py", "total=", "winner=")
        win = winner.commit(); self.assertTrue(win["ok"])
        winner_bytes = (store.current_source / "app/service.py").read_bytes()
        with self.assertRaisesRegex(ValueError, "STALE_BASE_REVISION"):
            older.commit()
        self.assertEqual((store.current_source / "app/service.py").read_bytes(), winner_bytes)
        self.assertNotIn(b"[", (store.current_source / "app/mathops.py").read_bytes())

    def test_recovery_from_current_revision_preserves_both_changes(self):
        store, base = self.make_store(); rejected = store.begin(base); winner = store.begin(base)
        rejected.stage_exact_patch("app/mathops.py", "return str(value)", "return f'[{value}]'")
        winner.stage_exact_patch("app/service.py", "total=", "winner=")
        self.assertTrue(winner.commit()["ok"])
        with self.assertRaisesRegex(ValueError, "STALE_BASE_REVISION"):
            rejected.commit()
        recovery = store.begin(store.current_revision)
        repaired = recovery.stage_exact_patch("app/mathops.py", "return str(value)", "return f'[{value}]'")
        self.assertEqual(repaired["immediate_transaction_check"]["status"], "PASS")
        self.assertTrue(recovery.commit()["ok"])
        self.assertIn("winner=", (store.current_source / "app/service.py").read_text())
        self.assertIn("f'[{value}]'", (store.current_source / "app/mathops.py").read_text())

    def test_commit_time_recheck_blocks_tampered_invalid_stage(self):
        store, base = self.make_store(); tx = store.begin(base)
        tx.stage_exact_patch("app/service.py", "total=", "checked=")
        (tx.staging / "app/service.py").write_text("def broken(\n", encoding="utf-8")
        result = tx.commit()
        self.assertEqual(result["error"], "COMMIT_CHECK_FAILED")
        self.assertEqual(store.current_revision, base)
        self.assertEqual(python_check(store.current_source)["status"], "PASS")

    def test_exact_patch_and_path_guards(self):
        store, base = self.make_store(); tx = store.begin(base)
        self.assertEqual(tx.stage_exact_patch("../escape.py", "x", "y")["error"], "PATH_NOT_ALLOWED")
        self.assertEqual(tx.stage_exact_patch("app/service.py", "not-present", "x")["error"], "EXACT_MATCH_COUNT")


if __name__ == "__main__":
    unittest.main()
