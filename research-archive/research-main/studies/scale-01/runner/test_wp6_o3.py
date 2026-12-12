import itertools
import unittest

from wp6_o3 import ARMS, evaluate


class O3Tests(unittest.TestCase):
    def setUp(self):
        self.schedule = [dict(task=task, size=size, arm=arm, repeat=repeat)
                         for task, size, arm, repeat in
                         itertools.product(("L01", "X02", "D05"), ("S1", "S4"), ARMS, (1, 2))]
        self.rows = []
        for entry in self.schedule:
            total = {"N": 90, "T0": 110, "T1": 100}[entry["arm"]]
            self.rows.append(dict(entry=entry, freeze_sha256="freeze", status="PASS",
                                  usage=[{"total": total}], reported_token_total=total, http_requests=1,
                                  stop_reason="PUBLISHED_AND_REOPENED",
                                  service={"verification_receipt": {"status": "PASS", "project_revision": "r",
                                      "checks": {"check": "PASS", "build": "PASS", "test": "PASS"}}}))

    def result(self):
        return evaluate(self.schedule, self.rows, "freeze")

    def s4(self, arm):
        return [row for row in self.rows if row["entry"]["arm"] == arm and row["entry"]["size"] == "S4"]

    def test_strict_headroom_and_failed_slot_cost(self):
        self.assertEqual(self.result()["status"], "PASS")
        self.s4("N")[0].update(status="FAIL", stop_reason="OBSERVATION_LIMIT")
        result = self.result()
        self.assertEqual(result["status"], "STOP")
        self.assertEqual(result["by_size"]["S4"]["N"]["tokens"], 540)
        self.assertEqual(result["by_size"]["S4"]["N"]["observation_stops"], 1)

    def test_parity_against_t1_stops(self):
        for row in self.s4("N"):
            row.update(usage=[{"total": 100}], reported_token_total=100)
        result = self.result()
        self.assertEqual(result["status"], "STOP")
        self.assertTrue(result["comparisons"]["T0"]["strictly_lower"])
        self.assertFalse(result["comparisons"]["T1"]["strictly_lower"])

    def test_zero_correct_is_not_infinite_savings(self):
        for row in self.s4("T1"):
            row.update(status="FAIL", stop_reason="stop")
        self.assertEqual(self.result()["status"], "INELIGIBLE")
        for row in self.s4("N"):
            row.update(status="FAIL", stop_reason="stop")
        self.assertEqual(self.result()["status"], "STOP")

    def test_incomplete_wrong_freeze_or_unknown_is_ineligible(self):
        row = self.rows.pop()
        self.assertEqual(self.result()["status"], "INELIGIBLE")
        self.rows.append(row)
        row["freeze_sha256"] = "other"
        self.assertEqual(self.result()["status"], "INELIGIBLE")
        row["freeze_sha256"] = "freeze"
        row["usage"] = [{"total": None}]
        self.assertEqual(self.result()["status"], "INELIGIBLE")

    def test_missing_independent_behavior_receipt_is_ineligible(self):
        self.rows[0]["service"] = {}
        self.assertEqual(self.result()["reason"], "INDEPENDENT_CORRECTNESS_NOT_VERIFIED")
