"""Pure, lossless logical Chat request -> stateless Responses wire adapter."""
import copy

VERSION = 'alva.04b.responses-transport-amendment-01.v1'


def convert(logical):
    assert set(logical) == {'model', 'messages', 'tools', 'reasoning_effort',
                            'max_completion_tokens', 'parallel_tool_calls'}
    assert logical['model'] == 'gpt-5.6-luna'
    assert logical['reasoning_effort'] == 'high'
    assert logical['max_completion_tokens'] == 8192
    assert logical['parallel_tool_calls'] is False
    assert all(set(m) == {'role', 'content'} and isinstance(m['content'], str)
               and m['role'] in ('system', 'user', 'assistant') for m in logical['messages'])
    tools = []
    for wrapper in logical['tools']:
        assert set(wrapper) == {'type', 'function'} and wrapper['type'] == 'function'
        original = wrapper['function']
        assert {'name', 'description', 'parameters'} <= set(original)
        assert set(original) <= {'name', 'description', 'parameters', 'strict'}
        assert type(original.get('strict', False)) is bool
        tools.append({'type': 'function', **copy.deepcopy(original),
                      'strict': original.get('strict', False)})
    return {'model': logical['model'], 'input': copy.deepcopy(logical['messages']),
            'tools': tools, 'reasoning': {'effort': logical['reasoning_effort']},
            'max_output_tokens': logical['max_completion_tokens'],
            'parallel_tool_calls': False, 'store': False, 'background': False,
            'stream': False, 'truncation': 'disabled'}


def continuation(first, history, usage):
    body = copy.deepcopy(first)
    body['input'] = copy.deepcopy(history)
    body['max_output_tokens'] = min(8192, 32768 - usage['output_tokens'],
                                   120000 - usage['total_tokens'])
    assert body['max_output_tokens'] > 0
    return body


def append_output(history, response):
    # Preserve all items and opaque encrypted reasoning, without reconstruction.
    assert isinstance(response['output'], list)
    history.extend(copy.deepcopy(response['output']))


def usage_of(response):
    usage = response.get('usage')
    keys = ('input_tokens', 'output_tokens', 'total_tokens')
    if not isinstance(usage, dict) or any(type(usage.get(k)) is not int or usage[k] < 0 for k in keys):
        return None
    if usage['input_tokens'] + usage['output_tokens'] != usage['total_tokens']:
        return None
    return {**{k: usage[k] for k in keys}, 'raw': copy.deepcopy(usage)}


def stop_wave(result):
    return any(a['http_status'] == 400 for a in result['attempts'])
