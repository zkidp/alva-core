#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent.parent / "pilot-luna-v2"
sys.path.insert(0, str(PILOT))
import run_pilot as base
from repair_runtime import PROVIDER_MIN_REASON, budget_decision, old_request_body, request_body


class RepairBoundaryTests(unittest.TestCase):
    def test_boundaries(self):
        cases = [
            (100, 0, "BUDGET_EXHAUSTED", "FROZEN_BUDGET_EXHAUSTED"),
            (100, 1, "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON),
            (100, 3, "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON),
            (100, 15, "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON),
            (100, 16, "REQUEST", None),
            (15, 100, "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON),
            (16, 100, "REQUEST", None),
            (3, 3, "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON),
            (25988, 3, "BUDGET_EXHAUSTED", PROVIDER_MIN_REASON),
            (100, 17, "REQUEST", None),
        ]
        for output, total, action, reason in cases:
            with self.subTest(output=output, total=total):
                got = budget_decision(output, total)
                self.assertEqual(action, got["action"])
                self.assertEqual(reason, got["reason_code"])

    def test_eligible_request_bytes_equal_old_constructor(self):
        package = {"session_id": "TEST", "tools": [{"type": "function", "name": "x"}]}
        history = [{"role": "user", "content": [{"type": "input_text", "text": "x"}]}]
        for output, total in ((100, 16), (16, 100), (100, 17), (32768, 120000)):
            cap = budget_decision(output, total)["max_output_tokens"]
            repaired = base.canonical(request_body(base, package, history, cap))
            old = base.canonical(old_request_body(base, package, history, output, total))
            self.assertEqual(old, repaired)


if __name__ == "__main__":
    unittest.main()
