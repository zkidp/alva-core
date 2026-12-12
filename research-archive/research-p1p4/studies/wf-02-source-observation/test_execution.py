import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import acceptance
import evaluation
import run_comparison


class AcceptanceBasics(unittest.TestCase):
    def test_provider_usage_no_double_count(self):
        u = run_comparison.usage({'usage': {'input_tokens': 100, 'output_tokens': 20,
            'total_tokens': 120, 'input_tokens_details': {'cached_tokens': 80},
            'output_tokens_details': {'reasoning_tokens': 15}}})
        self.assertEqual(u['total_tokens'], 120)
        self.assertEqual(u['cached_input_tokens'], 80)
        for bad in ({}, {'usage': {'input_tokens': 100, 'output_tokens': 20, 'total_tokens': 135}}):
            with self.assertRaises(ValueError): run_comparison.usage(bad)
    def test_normal_parser(self):
        with patch("acceptance.subprocess.run", return_value=subprocess.CompletedProcess([], 0, "a BUILT\n\nb CACHED\n", "")):
            p, rows = acceptance.run("fixture", "/tmp")
            acceptance.success(p)
            self.assertEqual(rows, [["a", "BUILT"], ["b", "CACHED"]])

    def test_wrong_result(self):
        self.assertEqual(evaluation.classify_test({"returncode": 1, "stderr": "AssertionError: wrong result"}), "FAIL")
        with self.assertRaises(AssertionError):
            acceptance.success(subprocess.CompletedProcess([], 1, "", "bad"))

    def test_missing_executable(self):
        r = evaluation.execute(["/nonexistent/wf02-fixture-executable"])
        self.assertEqual(evaluation.classify_test(r), "INFRASTRUCTURE_HOLD")

    def test_missing_artifact(self):
        self.assertEqual(evaluation.classify_test({"returncode": 1, "stdout": '{"status":"FAIL","reason":"missing output"}', "stderr": ""}), "FAIL")

    def test_compile_failure(self):
        with patch("evaluation.execute", return_value={"returncode": 1, "stdout": "", "stderr": "E_TYPE type mismatch"}):
            r = evaluation.evaluate("alva", "/tmp/project", "/tmp/out", "W02-1", "/tmp/trusted")
            self.assertEqual(r["status"], "COMPILE_FAIL")
            self.assertFalse(r["tests"])

    def test_infrastructure_timeout(self):
        with patch("evaluation.subprocess.run", side_effect=subprocess.TimeoutExpired("fixture", 1)):
            self.assertEqual(evaluation.classify_test(evaluation.execute(["fixture"])), "INFRASTRUCTURE_HOLD")

    def test_parser_bug_not_task_failure(self):
        self.assertEqual(evaluation.classify_test({"returncode": 1, "stderr": "Traceback\nValueError"}), "ACCEPTANCE_HOLD")


if __name__ == "__main__":
    unittest.main()
