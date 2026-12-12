import unittest
from replay import classify, drain_dispatch


class FakeEpisode:
    def __init__(self):
        self.usage = {'provider_requests': 9, 'tool_calls': 4,
                      'total_tokens': 125000, 'output_tokens': 9000}

    def dispatch(self, name, arguments):
        assert self.usage['provider_requests'] == 0
        assert self.usage['total_tokens'] == 0
        assert self.usage['output_tokens'] == 0
        self.usage['tool_calls'] += 1
        return {'ok': True, 'execution': {'state': 'mutation_staged'}}


class ReplayTests(unittest.TestCase):
    def test_drain_restores_provider_ledger_only(self):
        episode = FakeEpisode()
        result = drain_dispatch(episode, 'change_field', {'x': 'y'})
        self.assertTrue(result['ok'])
        self.assertEqual(episode.usage, {'provider_requests': 9, 'tool_calls': 5,
                                        'total_tokens': 125000, 'output_tokens': 9000})

    def test_classification(self):
        self.assertEqual(classify('I', {'ok': True}), 'INSPECTION_SUCCEEDED')
        self.assertEqual(classify('M', {'ok': True, 'execution': {'state': 'mutation_staged'}}),
                         'MUTATION_ACCEPTED')
        self.assertEqual(classify('M', {'ok': False}), 'MUTATION_REJECTED')
        self.assertEqual(classify('C', {'ok': True}), 'CHECK_PASSED')
        self.assertEqual(classify('K', {'ok': False}), 'COMMIT_FAILED')


if __name__ == '__main__':
    unittest.main()
