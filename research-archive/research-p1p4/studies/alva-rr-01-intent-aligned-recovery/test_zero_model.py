"""Deterministic cross-layer tests for the RR-01 host; no provider calls."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from runtime import Host, RR005, tool_definitions, validate_args


class RR01HostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        population = json.loads(
            (RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8")
        )["population"]
        cls.task = population[0]
        cls.schemas = {
            tool["name"]: tool["parameters"] for tool in tool_definitions()
        }

    def make_host(self, arm: str, root: Path) -> Host:
        return Host(self.task, arm, root / arm / "workspace", root / arm / "evidence")

    def test_arm_isolation_and_truthful_recovery(self) -> None:
        with tempfile.TemporaryDirectory(prefix="rr01-test-") as temp:
            root = Path(temp)
            a0 = self.make_host("A0", root)
            a1 = self.make_host("A1", root)
            self.assertEqual(a0.source, a1.source)
            self.assertEqual(a0.revision, a1.revision)

            operation = self.task["authorized_operation"]
            base = self.task["base_state"]["revision"]
            out0, stop0 = a0.dispatch("recover_operation", {"base_revision": base, "operation": operation})
            out1, stop1 = a1.dispatch("recover_operation", {"base_revision": base, "operation": operation})
            self.assertIsNone(stop0)
            self.assertIsNone(stop1)
            self.assertEqual(a0.source, a1.source)
            self.assertEqual(a0.revision, a1.revision)
            self.assertEqual(out0["result"]["status"], "SUCCESS")
            self.assertIn(out1["result"]["outcome"], {"RECOVERY_APPLIED", "RECOVERY_ALREADY_SATISFIED"})
            self.assertEqual(out1["result"]["witness_status"], "SATISFIED")
            self.assertTrue(a1._public_test()["pass"])

    def test_real_read_search_edit_check_and_stale_gate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="rr01-test-") as temp:
            host = self.make_host("A1", Path(temp))
            revision = host.revision
            read, stop = host.dispatch("read", {"revision": revision, "path": "main.alva", "start": 0, "limit": 2})
            self.assertTrue(read["ok"])
            self.assertIsNone(stop)
            self.assertIn("actual_range", read["result"])
            search, _ = host.dispatch("search", {"revision": revision, "text": "(module"})
            self.assertTrue(search["ok"])
            self.assertIsInstance(search["result"], list)
            old = host.source.decode("utf-8").splitlines()[0]
            edited, _ = host.dispatch("source_edit", {"revision": revision, "path": "main.alva", "old": old, "new": old + " "})
            self.assertTrue(edited["ok"])
            stale, stale_stop = host.dispatch("check", {"revision": revision})
            self.assertFalse(stale["ok"])
            self.assertEqual(stale["error"]["code"], "STALE_REVISION")
            self.assertEqual(stale_stop, "CONFLICT_TAIL_STOP")
            checked, _ = host.dispatch("check", {"revision": host.revision})
            self.assertTrue(checked["ok"])
            self.assertTrue(checked["result"]["pass"])

    def test_argument_envelope(self) -> None:
        valid, error = validate_args(self.schemas["read"], {"revision": "r", "path": "main.alva", "start": 0, "limit": 1})
        self.assertIsNotNone(valid)
        self.assertIsNone(error)
        _, missing = validate_args(self.schemas["read"], {"revision": "r", "path": "main.alva", "start": 0})
        self.assertEqual(missing["code"], "MISSING_REQUIRED_ARGUMENT")
        _, unknown = validate_args(self.schemas["revision"], {"extra": True})
        self.assertEqual(unknown["code"], "UNKNOWN_ARGUMENT")
        _, wrong = validate_args(self.schemas["read"], {"revision": "r", "path": "main.alva", "start": "0", "limit": 1})
        self.assertEqual(wrong["code"], "INVALID_ARGUMENT_TYPE")


if __name__ == "__main__":
    unittest.main()
