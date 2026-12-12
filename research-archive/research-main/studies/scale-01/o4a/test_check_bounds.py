import unittest

from check_bounds import endpoints


class BoundsTest(unittest.TestCase):
    def test_strict_equality_never_passes(self):
        decision, _, _ = endpoints(dict.fromkeys(("T0", "T1", "N"), 10),
                                   dict.fromkeys(("T0", "T1", "N"), 1),
                                   dict.fromkeys(("T0", "T1", "N"), 0), 2)
        self.assertEqual(decision, "BOUND_STOP")

    def test_all_endpoints_can_pass(self):
        decision, _, _ = endpoints({"T0": 100, "T1": 100, "N": 1},
                                   {"T0": 5, "T1": 5, "N": 4},
                                   {"T0": 1, "T1": 1, "N": 2}, 2)
        self.assertEqual(decision, "BOUND_PASS")

    def test_zero_comparator_can_become_eligible(self):
        decision, counts, _ = endpoints({"T0": 100, "T1": 100, "N": 1},
                                        {"T0": 0, "T1": 5, "N": 4},
                                        {"T0": 1, "T1": 1, "N": 2}, 2)
        self.assertEqual(decision, "BOUND_UNDETERMINED")
        self.assertGreater(counts["INELIGIBLE"], 0)
        self.assertGreater(counts["PASS"], 0)
