"""Deterministic loop checks; no network, no credentials."""
import copy
import json
import unittest
import run


class Runtime:
    def __init__(self):
        self.finished = False
        self.tool_events = []
        self.state = 'before'

    def execute(self, name, arguments):
        before = self.state
        result = {'status': 'PASS'}
        if name == 'apply_text_patch':
            if arguments.get('content') == 'valid':
                self.state = 'after'
                result = {'applied': True}
            else:
                result = {'applied': False}
        if name == 'finish':
            self.finished = True
        self.tool_events.append({'tool': name, 'before_sha256': before,
                                 'after_sha256': self.state, 'result': result})
        return result


class LoopTests(unittest.TestCase):
    def setUp(self):
        self.package = {'history': [{'role': 'user', 'content': 'public task'}],
                        'instructions': 'public', 'tools': [], 'pair_id': 'shared',
                        'remaining_total': 120000, 'remaining_output': 32768}

    def execute(self, single, names, package=None):
        bodies = []
        def request(ordinal, payload):
            bodies.append(copy.deepcopy(payload))
            name = names[ordinal - 1]
            output = [] if name is None else [{'type': 'function_call', 'name': name,
                      'arguments': json.dumps({'content': 'valid'}), 'call_id': str(ordinal)}]
            return {'output': output}, {'usage': {'total_tokens': 100, 'output_tokens': 10},
                    'request_body_sha256': run.digest(run.canonical(payload))}
        runtime = Runtime()
        result = run.loop(package or self.package, runtime, request, single)
        return result, bodies, runtime

    def test_only_response_limit_changes(self):
        names = ['inspect_project', 'apply_text_patch', 'check_project', 'finish']
        single, a, ra = self.execute(True, names)
        iterative, b, rb = self.execute(False, names)
        self.assertEqual(a[0], b[0])
        self.assertEqual(single['provider_requests'], 1)
        self.assertEqual(iterative['provider_requests'], 4)
        self.assertEqual(ra.state, 'before')
        self.assertEqual(rb.state, 'after')
        self.assertIsNone(single['first_mutating_response_ordinal'])
        self.assertEqual(iterative['first_mutating_response_ordinal'], 2)
        self.assertEqual(len(self.package['history']), 1)

    def test_single_executes_patch_before_stop(self):
        result, _, runtime = self.execute(True, ['apply_text_patch'])
        self.assertEqual(result['successful_patches'], 1)
        self.assertEqual(runtime.state, 'after')

    def test_compiler_pass_not_completion(self):
        result, _, _ = self.execute(False, ['check_project', 'inspect_project', 'finish'])
        self.assertEqual(result['provider_requests'], 3)

    def test_budget_guard_no_provider_call(self):
        package = {**self.package, 'remaining_total': 15}
        result, bodies, _ = self.execute(False, [], package)
        self.assertEqual(bodies, [])
        self.assertTrue(result['budget_exhaustion'])

    def test_no_tool_completion(self):
        result, _, _ = self.execute(False, [None])
        self.assertEqual(result['terminal'], 'MODEL_DECLARED_COMPLETE')

    def test_wall_limit_no_provider_call(self):
        ticks = iter([0, 1200, 1200])
        def forbidden(*args):
            self.fail('provider called after wall limit')
        result = run.loop(self.package, Runtime(), forbidden, False, clock=lambda: next(ticks))
        self.assertEqual(result['terminal'], 'WALLCLOCK_EXHAUSTED')

    def test_all_calls_in_single_response_execute(self):
        def request(ordinal, payload):
            return {'output': [{'type': 'function_call', 'name': name, 'call_id': name,
                                'arguments': '{"content":"valid"}'}
                               for name in ['inspect_project', 'apply_text_patch', 'finish']]}, {
                'usage': {'total_tokens': 20, 'output_tokens': 10}, 'request_body_sha256': 'test'}
        result = run.loop(self.package, Runtime(), request, True)
        self.assertEqual(result['tool_calls'], 3)
        self.assertEqual(result['first_mutating_response_ordinal'], 1)


if __name__ == '__main__':
    unittest.main()
