"""Zero-model contract tests; fake provider only."""
import copy
import json
import tempfile
import time
import unittest
from pathlib import Path
import run_responses as run
from adapter import convert, continuation, append_output, usage_of, stop_wave


def logical():
    return {'model': 'gpt-5.6-luna', 'reasoning_effort': 'high',
            'max_completion_tokens': 8192, 'parallel_tool_calls': False,
            'messages': [{'role': 'system', 'content': 'unchanged public assignment'}],
            'tools': [{'type': 'function', 'function': {'name': 'inspect_project',
                'description': 'unchanged', 'parameters': {'type': 'object',
                'properties': {'optional': {'type': 'string'}}, 'required': []}}}]}


class FakeEpisode:
    def __init__(self):
        self.first_request = logical()
        self.usage = dict(provider_requests=0, tool_calls=0, total_tokens=0, output_tokens=0)
        self.started = time.monotonic()
        self.committed = False
        self.agent = type('A', (), {'history': []})()
        self.loop = type('L', (), {'conversation': []})()

    def budget_available(self, for_new_request=False):
        return not self.committed and self.usage['provider_requests'] < 32

    def record_provider_usage(self, total, output):
        self.usage['provider_requests'] += 1
        self.usage['total_tokens'] += total
        self.usage['output_tokens'] += output

    def dispatch(self, name, arguments):
        self.usage['tool_calls'] += 1
        return {'ok': True, 'public': 'unchanged'}


class FakeProvider:
    def __init__(self, responses):
        self.responses = responses
        self.bodies = []

    def request(self, body, *args):
        self.bodies.append(json.loads(body))
        value, status = self.responses[len(self.bodies) - 1]
        return value, {'usage': usage_of(value), 'http_status': status, 'transport_exception_type': None}


def response(output):
    return {'id': 'resp_fake', 'model': 'gpt-5.6-luna', 'status': 'completed',
            'output': output, 'usage': {'input_tokens': 20, 'output_tokens': 5, 'total_tokens': 25}}


class Tests(unittest.TestCase):
    def test_mapping_and_no_schema_normalization(self):
        original = logical()
        saved = copy.deepcopy(original)
        wire = convert(original)
        self.assertEqual(original, saved)
        self.assertEqual(wire['input'], original['messages'])
        self.assertEqual(wire['tools'][0]['parameters'], original['tools'][0]['function']['parameters'])
        self.assertIs(wire['tools'][0]['strict'], False)
        self.assertNotIn('mode', wire['reasoning'])
        self.assertEqual(wire['reasoning'], {'effort': 'high'})
        self.assertTrue({'temperature', 'top_p', 'previous_response_id', 'conversation'}.isdisjoint(wire))

    def test_explicit_strict_preserved(self):
        original = logical()
        original['tools'][0]['function']['strict'] = True
        self.assertIs(convert(original)['tools'][0]['strict'], True)

    def test_no_lossy_unknown_fields(self):
        original = logical()
        original['temperature'] = 1
        with self.assertRaises(AssertionError):
            convert(original)

    def test_continuation_caps(self):
        self.assertEqual(continuation(convert(logical()), [], {'total_tokens': 119950,
                         'output_tokens': 32760})['max_output_tokens'], 8)

    def test_usage_unknown_and_mismatch(self):
        self.assertIsNone(usage_of({}))
        self.assertIsNone(usage_of({'usage': {'input_tokens': 1, 'output_tokens': 2, 'total_tokens': 2}}))
        self.assertEqual(usage_of(response([]))['total_tokens'], 25)

    def test_full_history_and_function_outputs(self):
        outputs = [{'type': 'reasoning', 'id': 'rs_fake', 'summary': [], 'encrypted_content': 'opaque'},
                   {'type': 'function_call', 'id': 'fc_fake', 'call_id': 'call_fake',
                    'name': 'inspect_project', 'arguments': '{}', 'status': 'completed'}]
        provider = FakeProvider([(response(outputs), 200), (response([]), 200)])
        with tempfile.TemporaryDirectory() as folder:
            result = run.execute_loop(FakeEpisode(), run.encoded(convert(logical())), provider, Path(folder))
        history = provider.bodies[1]['input']
        self.assertEqual(history[1:3], outputs)
        self.assertEqual(history[3]['type'], 'function_call_output')
        self.assertEqual(history[3]['call_id'], 'call_fake')
        self.assertEqual(len(provider.bodies), 2)
        self.assertEqual(result['usage']['tool_calls'], 1)

    def test_first_400_stops_no_retry(self):
        provider = FakeProvider([({}, 400)])
        with tempfile.TemporaryDirectory() as folder:
            result = run.execute_loop(FakeEpisode(), run.encoded(convert(logical())), provider, Path(folder))
        self.assertTrue(stop_wave(result))
        self.assertEqual(len(provider.bodies), 1)
        self.assertIsNone(result['usage']['total_tokens'])

    def test_unknown_usage_fails_closed(self):
        item = response([])
        del item['usage']
        provider = FakeProvider([(item, 200)])
        with tempfile.TemporaryDirectory() as folder:
            result = run.execute_loop(FakeEpisode(), run.encoded(convert(logical())), provider, Path(folder))
        self.assertEqual(result['terminal'], 'UNKNOWN_USAGE_FAIL_CLOSED')
        self.assertEqual(result['usage']['provider_requests'], 1)
        self.assertIsNone(result['usage']['output_tokens'])


if __name__ == '__main__':
    unittest.main()
