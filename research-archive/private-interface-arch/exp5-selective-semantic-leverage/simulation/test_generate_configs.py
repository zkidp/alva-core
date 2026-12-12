from __future__ import annotations

import unittest

import generate_configs as gc


class ConfigGridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.size = gc.size_validation_scenarios(studies=10)
        cls.operating = gc.operating_characteristic_scenarios(studies=10)

    def test_complete_counts_and_unique_ids(self) -> None:
        gc.validate_grid(self.size, self.operating)
        self.assertEqual(len(self.size), 594)
        self.assertEqual(len(self.operating), 1224)
        ids = [scenario.scenario_id for scenario in [*self.size, *self.operating]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_odd_within_family_weak_null_uses_zero_extra(self) -> None:
        scenario = next(
            item
            for item in self.size
            if item.scenario_id == "size-n15-b60-low-weak-within"
        )
        for family in gc.FAMILIES:
            groups = [group for group in scenario.groups if group.family == family]
            self.assertEqual(sorted(group.count for group in groups), [1, 7, 7])
            self.assertEqual(sorted(group.target_delta for group in groups), [-0.15, 0.0, 0.15])
            weighted = sum(group.count * group.target_delta for group in groups)
            self.assertAlmostEqual(weighted, 0.0)

    def test_weak_null_crosses_high_heterogeneity(self) -> None:
        ids = {scenario.scenario_id for scenario in self.size}
        self.assertIn("size-n24-b80-high-weak-a-1", ids)
        self.assertIn("size-n24-b80-high-weak-b-3", ids)
        self.assertIn("size-n24-b80-high-weak-within", ids)

    def test_core_and_diagnostic_classification(self) -> None:
        by_id = {scenario.scenario_id: scenario for scenario in self.operating}
        self.assertEqual(
            by_id["power-n10-b40-low-dp015-distributed"].classification,
            "core",
        )
        self.assertEqual(
            by_id["power-n10-b40-high-dp015-distributed"].classification,
            "diagnostic",
        )
        self.assertEqual(
            by_id["power-n10-b40-low-dp015-set-only"].classification,
            "diagnostic",
        )


if __name__ == "__main__":
    unittest.main()
