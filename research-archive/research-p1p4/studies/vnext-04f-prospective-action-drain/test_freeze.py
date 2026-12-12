import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class FreezeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schedule = json.loads((HERE / 'freeze/SCHEDULE.json').read_text('utf-8'))
        cls.bindings = json.loads((HERE / 'freeze/REQUEST-BINDINGS.json').read_text('utf-8'))

    def test_population(self):
        self.assertEqual(len(self.schedule), 192)
        self.assertEqual({r['policy'] for r in self.schedule}, {'OLD', 'DRAIN'})
        self.assertEqual(sum(r['policy'] == 'OLD' for r in self.schedule), 96)

    def test_pair_identical_hashes(self):
        for pair in range(1, 97):
            rows = [r for r in self.bindings if r['pair_index'] == pair]
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]['first_request_sha256'], rows[1]['first_request_sha256'])
            self.assertEqual({r['policy'] for r in rows}, {'OLD', 'DRAIN'})

    def test_balanced_order(self):
        self.assertEqual(sum(self.schedule[i]['policy'] == 'OLD' for i in range(0, 192, 2)), 48)
        self.assertEqual(sum(self.schedule[i]['policy'] == 'DRAIN' for i in range(0, 192, 2)), 48)

    def test_zero_model_preflight(self):
        result = json.loads((HERE / 'freeze/ZERO-MODEL-PREFLIGHT.json').read_text('utf-8'))
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['model_calls_executed'], 0)
        self.assertEqual(result['snapshot_tool_occurrences'], 0)


if __name__ == '__main__':
    unittest.main()
