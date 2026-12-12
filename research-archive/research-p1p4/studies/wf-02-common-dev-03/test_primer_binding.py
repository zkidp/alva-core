"""Zero-provider validation of the frozen primer and paired accounting."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("wf02_dev03_tested", HERE / "run_single_development.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)
CONFIG = json.loads((HERE / "CONFIG.json").read_text())


class PrimerBindingTest(unittest.TestCase):
    def test_primer_scope_bytes_and_single_injection(self):
        primer = RUNNER.primer_text()
        lowered = primer.lower()
        for required in ("module", "dep", "export", "fn", "params", "returns", "record", "field",
                         "let", "if", "match", "result", "ok", "err", "fold", "call", "ref", "try", "catch"):
            self.assertIn(required, lowered)
        for forbidden in ("w02-1", "w02-2", "w02-3", "build_system", "missing dependency"):
            self.assertNotIn(forbidden, lowered)
        self.assertEqual(RUNNER.DEV02.sha(RUNNER.PRIMER_PATH), CONFIG["primer"]["sha256"])
        self.assertEqual(len(RUNNER.primer_bytes()), CONFIG["primer"]["utf8_bytes"])
        history = RUNNER.initial_history_with_primer(CONFIG, "revision")
        self.assertEqual(history[0]["content"].count(primer), 1)

    def test_exact_removal_changes_only_primer_bytes(self):
        history = RUNNER.initial_history_with_primer(CONFIG, "revision")
        body = RUNNER.COMMON_RUNNER.request_body(CONFIG, history, [])
        stripped = RUNNER.without_primer(body)
        self.assertEqual(stripped["input"][0]["content"], body["input"][0]["content"][:-len(RUNNER.primer_text())])
        self.assertEqual(stripped["input"][1:], body["input"][1:])
        self.assertEqual({k: v for k, v in stripped.items() if k != "input"},
                         {k: v for k, v in body.items() if k != "input"})

    def test_fallback_pair_is_explicit_and_does_not_change_full_count(self):
        counter = RUNNER.PairedPrimerInputTokenCounter(None, estimate_bytes_per_token=1)
        body = RUNNER.COMMON_RUNNER.request_body(CONFIG, RUNNER.initial_history_with_primer(CONFIG, "revision"), [])
        result = counter.count(body, "unused")
        self.assertEqual(result["kind"], "ESTIMATED_NOT_MEASURED")
        self.assertEqual(result["input_tokens"], result["primer_accounting"]["with_primer_input_tokens"])
        self.assertGreater(result["primer_accounting"]["incremental_primer_input_tokens"], 0)
        self.assertEqual(counter.external_calls, 0)


if __name__ == "__main__":
    unittest.main()
