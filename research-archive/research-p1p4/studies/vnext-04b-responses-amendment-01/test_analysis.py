"""Synthetic arithmetic/denominator tests, no provider or scientific data edits."""
import unittest
from analyze import estimated_cost, paired, summary, usage_of


class AnalysisTests(unittest.TestCase):
    def test_cache_write_not_omitted(self):
        usage = usage_of({'usage': {'input_tokens': 1000, 'output_tokens': 100,
            'total_tokens': 1100, 'input_tokens_details': {'cached_tokens': 500, 'cache_write_tokens': 400}}})
        self.assertAlmostEqual(estimated_cost(usage), .00025)

    def test_unknown_cost_not_zero(self):
        self.assertIsNone(estimated_cost(None))
        self.assertIsNone(estimated_cost({'input_tokens': 100, 'output_tokens': 1, 'raw': {}}))

    def test_paired_grain_and_sign(self):
        rows = []
        for i in range(1, 7):
            for arm in ('M', 'M+Csnap'):
                for direction in ('A_THEN_B', 'B_THEN_A'):
                    rows.append({'task_id': f'F{i}-TEST', 'arm': arm, 'direction': direction,
                                 'joint_correctness': arm == 'M+Csnap' and direction == 'B_THEN_A'})
        table = paired(rows)
        self.assertEqual(len(table), 6)
        self.assertTrue(all(t['D'] == .5 for t in table))
        result = summary(table)
        self.assertEqual(result['overall']['tasks'], 6)
        self.assertEqual(result['overall']['paired_mean_D'], .5)
        self.assertEqual(result['recovery_only_F1_F5']['tasks'], 5)
        self.assertEqual(result['controls_F6']['tasks'], 1)

    def test_incomplete_pair_rejected(self):
        with self.assertRaises(AssertionError):
            paired([{'task_id': 'F1-TEST', 'arm': 'M', 'direction': 'A_THEN_B', 'joint_correctness': True}])


if __name__ == '__main__':
    unittest.main()
