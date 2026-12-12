import json
import time
import unittest
from action_drain import (BUDGET, action_withheld_reason, drain_returned_actions,
                          execute_loop, frozen)


def logical(tools=('inspect_project',)):
    return {'model': 'gpt-5.6-luna', 'reasoning_effort': 'high',
        'max_completion_tokens': 8192, 'parallel_tool_calls': False,
        'messages': [{'role': 'user', 'content': 'frozen'}],
        'tools': [{'type': 'function', 'function': {'name': name, 'description': name,
            'parameters': {'type': 'object', 'properties': {}, 'required': [],
                           'additionalProperties': False}}} for name in tools]}


def call(name, ordinal=1, arguments='{}'):
    return {'type': 'function_call', 'call_id': f'call-{ordinal}',
            'name': name, 'arguments': arguments}


def response(calls, status='completed'):
    return {'id': 'response-1', 'model': 'gpt-5.6-luna', 'status': status,
            'output': calls}


class Provider:
    def __init__(self, responses, tokens=20):
        self.responses = list(responses)
        self.tokens = tokens
        self.requests = 0

    def request(self, body, folder, ordinal, timeout):
        self.requests += 1
        value = self.responses.pop(0)
        return value, {'http_status': 200, 'transport_exception_type': None,
            'usage': {'input_tokens': self.tokens - 1, 'output_tokens': 1,
                      'total_tokens': self.tokens}}


class Obj:
    def __init__(self, **values):
        self.__dict__.update(values)


class Episode:
    def __init__(self, names=('inspect_project',), result=None):
        self.first_request = logical(names)
        self.usage = {'provider_requests': 0, 'tool_calls': 0,
                      'total_tokens': 119990, 'output_tokens': 0}
        self.started = time.monotonic()
        self.committed = False
        self.cancelled = False
        self.agent = Obj(history=[])
        self.loop = Obj(conversation=[])
        self.result = result or {'ok': True}
        self.dispatched = []

    def record_provider_usage(self, total, output):
        self.usage['provider_requests'] += 1
        self.usage['total_tokens'] += total
        self.usage['output_tokens'] += output

    def budget_available(self, for_new_request=False):
        request_ok = self.usage['provider_requests'] < BUDGET['provider_requests']
        return (not self.committed and not self.cancelled and
                time.monotonic() - self.started < BUDGET['wall_seconds'] and
                (request_ok if for_new_request else True) and
                all(self.usage[key] < BUDGET[key]
                    for key in ('tool_calls', 'total_tokens', 'output_tokens')))

    def dispatch(self, name, arguments):
        # The test's starting usage crosses the provider-token limit after response.
        self.assert_provider_budget_temporarily_excluded = (
            self.usage['provider_requests'] == self.usage['total_tokens'] ==
            self.usage['output_tokens'] == 0)
        self.usage['tool_calls'] += 1
        self.dispatched.append(name)
        value = dict(self.result)
        if name == 'commit_transaction' and value.get('ok'):
            self.committed = True
        return value


class DrainTests(unittest.TestCase):
    def run_once(self, name, result=None, status='completed', names=None):
        names = names or (name,)
        episode = Episode(names, result)
        provider = Provider([response([call(name)], status)])
        first = frozen.encoded(frozen.convert(episode.first_request))
        return episode, provider, execute_loop(episode, first, provider, None)

    def test_01_pre_request_budget_exhausted_sends_nothing(self):
        episode = Episode()
        episode.usage['total_tokens'] = BUDGET['total_tokens']
        provider = Provider([])
        result = execute_loop(episode, frozen.encoded(frozen.convert(episode.first_request)), provider, None)
        self.assertEqual(provider.requests, 0)
        self.assertEqual(result['terminal'], 'BUDGET_EXHAUSTED')
        self.assertEqual(result['action_delivery_events'][0]['event'], 'next_provider_request_withheld')

    def test_02_completed_inspection_drains_after_token_crossing(self):
        episode, provider, result = self.run_once('inspect_project')
        self.assertEqual(episode.dispatched, ['inspect_project'])
        self.assertTrue(episode.assert_provider_budget_temporarily_excluded)
        self.assertEqual(result['terminal'], 'BUDGET_EXHAUSTED')

    def test_03_mutation_preserves_native_result(self):
        native = {'ok': True, 'execution': {'state': 'mutation_staged'}}
        episode, _, result = self.run_once('change_field', native)
        self.assertEqual(result['tools'][0]['result'], native)

    def test_04_check_drains(self):
        episode, _, result = self.run_once('check_transaction')
        self.assertEqual(episode.dispatched, ['check_transaction'])
        self.assertTrue(result['tools'][0]['result']['ok'])

    def test_05_commit_drains_and_terminates(self):
        episode, _, result = self.run_once('commit_transaction')
        self.assertTrue(episode.committed)
        self.assertEqual(result['terminal'], 'COMMITTED')

    def test_06_no_next_request_after_drain_exhausts_budget(self):
        _, provider, result = self.run_once('inspect_project')
        self.assertEqual(provider.requests, 1)
        self.assertEqual([e['event'] for e in result['action_delivery_events'][-2:]],
                         ['action_dispatched', 'next_provider_request_withheld'])

    def test_07_tool_limit_stops_remaining_batch(self):
        episode = Episode(('inspect_project',))
        episode.usage['tool_calls'] = BUDGET['tool_calls'] - 1
        calls = [call('inspect_project', 1), call('inspect_project', 2)]
        events, tools, history = [], [], []
        stopped = drain_returned_actions(episode, calls,
            {'inspect_project': {'type': 'object', 'properties': {}, 'required': []}},
            1, history, tools, events)
        self.assertEqual(stopped, 'TOOL_CALL_LIMIT')
        self.assertEqual(len(tools), 1)
        self.assertEqual(events[-1]['event'], 'action_withheld')

    def test_08_wall_and_cancel_withhold(self):
        episode = Episode()
        episode.cancelled = True
        self.assertEqual(action_withheld_reason(episode), 'CANCELLED')
        episode.cancelled = False
        episode.started -= BUDGET['wall_seconds'] + 1
        self.assertEqual(action_withheld_reason(episode), 'WALL_LIMIT')

    def test_09_forbidden_call_is_normally_rejected(self):
        episode = Episode(('inspect_project',))
        provider = Provider([response([call('forbidden_tool')])])
        result = execute_loop(episode, frozen.encoded(frozen.convert(episode.first_request)), provider, None)
        self.assertEqual(result['tools'][0]['invalid_arguments'], 'HOST_TOOL_NOT_EXPOSED')
        self.assertEqual(result['terminal'], 'RETURNED_ACTION_BATCH_STOPPED_MALFORMED_OR_FORBIDDEN')

    def test_10_incomplete_response_never_drains(self):
        episode, _, result = self.run_once('inspect_project', status='incomplete')
        self.assertEqual(episode.dispatched, [])
        self.assertEqual(result['tools'], [])
        self.assertEqual(result['action_delivery_events'][-1]['reason'], 'INCOMPLETE_RESPONSE')

    def test_11_conflict_stops_old_state_remainder(self):
        episode = Episode(('change_field',), {'ok': False, 'error_code': 'E_AEP_CONFLICT'})
        calls = [call('change_field', 1), call('change_field', 2)]
        events, tools, history = [], [], []
        stopped = drain_returned_actions(episode, calls,
            {'change_field': {'type': 'object', 'properties': {}, 'required': []}},
            1, history, tools, events)
        self.assertEqual(stopped, 'CONFLICT')
        self.assertEqual(len(tools), 1)
        self.assertEqual(events[-1]['reason'], 'PRIOR_ACTION_CONFLICT')

    def test_12_received_and_dispatched_are_distinct_events(self):
        _, _, result = self.run_once('inspect_project')
        kinds = [e['event'] for e in result['action_delivery_events']]
        self.assertEqual(kinds[:3], ['response_received', 'action_received', 'action_dispatched'])


if __name__ == '__main__':
    unittest.main()
