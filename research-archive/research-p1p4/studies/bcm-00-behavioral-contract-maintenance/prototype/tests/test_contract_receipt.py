from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1]))

from contract_receipt import assert_current, canonical_json, digest_paths, verify


class ReceiptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "program.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
        (self.root / "contract_test.py").write_text(
            "from program import add\nassert add(2, 3) == 5\n", encoding="utf-8"
        )
        contract_hash, _ = digest_paths(self.root, ["contract_test.py"])
        self.policy = self.root / "policy.json"
        self.policy.write_bytes(
            canonical_json(
                {
                    "schema": "alva.bcm.contract-policy.v1",
                    "contract_id": "demo-addition",
                    "contract_source": {
                        "kind": "PUBLIC_REQUIREMENT",
                        "uri": "https://example.invalid/public-requirement",
                    },
                    "subject_paths": ["*.py"],
                    "contract_paths": ["contract_test.py"],
                    "authorized_contract_sha256": contract_hash,
                    "command": [sys.executable, "contract_test.py"],
                    "timeout_seconds": 2,
                }
            )
        )
        self.receipt = self.root / "receipt.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def policy_data(self) -> dict:
        return json.loads(self.policy.read_text(encoding="utf-8"))

    def write_policy(self, value: dict) -> None:
        self.policy.write_bytes(canonical_json(value))

    def test_valid_current_receipt(self) -> None:
        result = verify(self.policy, self.root, self.receipt)
        self.assertEqual("PASS", result["outcome"])
        self.assertEqual("CURRENT_PASS", assert_current(self.policy, self.root, self.receipt)["status"])

    def test_behavioral_error_is_fail(self) -> None:
        (self.root / "program.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
        result = verify(self.policy, self.root, self.receipt)
        self.assertEqual("FAIL", result["outcome"])
        self.assertEqual("CURRENT_FAIL", assert_current(self.policy, self.root, self.receipt)["status"])

    def test_unrelated_edit_makes_full_tree_receipt_stale(self) -> None:
        verify(self.policy, self.root, self.receipt)
        (self.root / "notes.py").write_text("NOTE = 'unrelated'\n", encoding="utf-8")
        self.assertEqual("STALE_EVIDENCE", assert_current(self.policy, self.root, self.receipt)["status"])

    def test_contract_weakening_requires_review(self) -> None:
        verify(self.policy, self.root, self.receipt)
        (self.root / "contract_test.py").write_text("assert True\n", encoding="utf-8")
        result = verify(self.policy, self.root, self.receipt)
        self.assertEqual("SPEC_CHANGED_REVIEW_REQUIRED", result["outcome"])

    def test_timeout_is_unknown(self) -> None:
        policy = self.policy_data()
        policy["command"] = [sys.executable, "-c", "import time; time.sleep(1)"]
        policy["timeout_seconds"] = 0.01
        self.write_policy(policy)
        self.assertEqual("UNKNOWN_TIMEOUT", verify(self.policy, self.root, self.receipt)["outcome"])

    def test_unsupported_verifier_is_unknown(self) -> None:
        policy = self.policy_data()
        policy["command"] = ["definitely-not-an-installed-verifier"]
        self.write_policy(policy)
        self.assertEqual("UNKNOWN_UNSUPPORTED", verify(self.policy, self.root, self.receipt)["outcome"])

    def test_noncontract_exit_code_is_unknown(self) -> None:
        policy = self.policy_data()
        policy["command"] = [sys.executable, "-c", "raise SystemExit(2)"]
        self.write_policy(policy)
        self.assertEqual("UNKNOWN_VERIFIER_ERROR", verify(self.policy, self.root, self.receipt)["outcome"])

    def test_changed_verifier_requires_reverification(self) -> None:
        verify(self.policy, self.root, self.receipt)
        policy = self.policy_data()
        policy["command"] = [sys.executable, "-c", "raise SystemExit(0)"]
        self.write_policy(policy)
        self.assertEqual(
            "VERIFIER_CHANGED_REVERIFY_REQUIRED",
            assert_current(self.policy, self.root, self.receipt)["status"],
        )

    def test_new_legal_revision_needs_new_receipt(self) -> None:
        verify(self.policy, self.root, self.receipt)
        (self.root / "program.py").write_text(
            "def add(a, b):\n    # behavior-preserving maintenance\n    return a + b\n", encoding="utf-8"
        )
        self.assertEqual("STALE_EVIDENCE", assert_current(self.policy, self.root, self.receipt)["status"])
        self.assertEqual("PASS", verify(self.policy, self.root, self.receipt)["outcome"])
        self.assertEqual("CURRENT_PASS", assert_current(self.policy, self.root, self.receipt)["status"])

    def test_receipt_tamper_is_rejected(self) -> None:
        verify(self.policy, self.root, self.receipt)
        receipt = json.loads(self.receipt.read_text(encoding="utf-8"))
        receipt["outcome"] = "FAIL"
        self.receipt.write_bytes(canonical_json(receipt))
        self.assertEqual("INVALID_RECEIPT_DIGEST", assert_current(self.policy, self.root, self.receipt)["status"])


if __name__ == "__main__":
    unittest.main()
