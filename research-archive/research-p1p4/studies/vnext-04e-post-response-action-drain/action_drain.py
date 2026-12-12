"""Post-response action delivery policy; no provider client is created here."""
from __future__ import annotations
import argparse
import copy
import importlib.util
import json
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RESPONSES = REPO / 'studies/vnext-04b-responses-amendment-01'
sys.path.insert(0, str(RESPONSES))
spec = importlib.util.spec_from_file_location('frozen_04b_responses', RESPONSES / 'run_responses.py')
frozen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frozen)
BUDGET = frozen.BUDGET


def request_withheld_reason(episode, now=None):
    now = time.monotonic() if now is None else now
    if episode.committed:
        return 'WORKFLOW_TERMINATED'
    if getattr(episode, 'cancelled', False):
        return 'CANCELLED'
    if now - episode.started >= BUDGET['wall_seconds']:
        return 'WALL_LIMIT'
    for key, reason in (('provider_requests', 'PROVIDER_REQUEST_LIMIT'),
                        ('tool_calls', 'TOOL_CALL_LIMIT'), ('total_tokens', 'TOTAL_TOKEN_LIMIT'),
                        ('output_tokens', 'OUTPUT_TOKEN_LIMIT')):
        if episode.usage[key] >= BUDGET[key]:
            return reason
    return None


def action_withheld_reason(episode, now=None):
    now = time.monotonic() if now is None else now
    if episode.committed:
        return 'WORKFLOW_TERMINATED'
    if getattr(episode, 'cancelled', False):
        return 'CANCELLED'
    if now - episode.started >= BUDGET['wall_seconds']:
        return 'WALL_LIMIT'
    if episode.usage['tool_calls'] >= BUDGET['tool_calls']:
        return 'TOOL_CALL_LIMIT'
    return None


def dispatch_without_provider_budget(episode, name, arguments):
    """Call the frozen dispatcher while excluding completed-request counters."""
    preserved = {key: episode.usage[key]
                 for key in ('provider_requests', 'total_tokens', 'output_tokens')}
    episode.usage.update(provider_requests=0, total_tokens=0, output_tokens=0)
    try:
        return episode.dispatch(name, arguments)
    finally:
        episode.usage.update(preserved)


def withhold(events, calls, start, reason, ordinal):
    for call in calls[start:]:
        events.append({'event': 'action_withheld', 'response_ordinal': ordinal,
                       'call_id': call.get('call_id'), 'name': call.get('name'), 'reason': reason})


def drain_returned_actions(episode, calls, schemas, ordinal, history, tools, events, folder=None):
    for call in calls:
        events.append({'event': 'action_received', 'response_ordinal': ordinal,
                       'call_id': call.get('call_id'), 'name': call.get('name')})
    for index, call in enumerate(calls):
        gate = action_withheld_reason(episode)
        if gate:
            withhold(events, calls, index, gate, ordinal)
            return gate
        if not isinstance(call.get('call_id'), str) or not call['call_id']:
            withhold(events, calls, index, 'MALFORMED_CALL_ID', ordinal)
            return 'MALFORMED_CALL_ID'
        name, arguments, invalid = frozen.old.tool_arguments({'function': call}, schemas)
        before = episode.usage['tool_calls']
        native_before = len(episode.agent.history)
        history_before = len(episode.loop.conversation)
        if invalid:
            episode.usage['tool_calls'] += 1
            result = {'ok': False, 'error_code': invalid}
        else:
            result = dispatch_without_provider_budget(episode, name, arguments)
            if episode.usage['tool_calls'] == before:
                episode.usage['tool_calls'] += 1
        transport_result = copy.deepcopy(result)
        if result.get('error_code') == 'E_AEP_CONFLICT':
            transport_result['host_recovery_observations'] = copy.deepcopy(
                episode.loop.conversation[history_before:])
        history.append({'type': 'function_call_output', 'call_id': call['call_id'],
                        'output': frozen.encoded(transport_result).decode('utf-8')})
        row = {'response_ordinal': ordinal, 'tool_call_id': call['call_id'], 'name': name,
               'arguments': arguments, 'result': result, 'transport_result': transport_result,
               'invalid_arguments': invalid, 'metered_tool_calls': episode.usage['tool_calls'] - before,
               'native_records': copy.deepcopy(episode.agent.history[native_before:])}
        tools.append(row)
        if folder is not None:
            frozen.save(folder / 'tools' / f'{len(tools):03d}.json', row)
        events.append({'event': 'action_dispatched', 'response_ordinal': ordinal,
                       'call_id': call['call_id'], 'name': name, 'ok': bool(result.get('ok')),
                       'error_code': result.get('error_code')})
        if invalid:
            withhold(events, calls, index + 1, 'PRIOR_ACTION_MALFORMED_OR_FORBIDDEN', ordinal)
            return 'MALFORMED_OR_FORBIDDEN'
        if result.get('error_code') == 'E_AEP_CONFLICT':
            withhold(events, calls, index + 1, 'PRIOR_ACTION_CONFLICT', ordinal)
            return 'CONFLICT'
        if episode.committed:
            withhold(events, calls, index + 1, 'WORKFLOW_TERMINATED', ordinal)
            return 'COMMITTED'
    return None


def execute_loop(episode, first_bytes, provider, folder):
    first = json.loads(first_bytes)
    assert first == frozen.convert(episode.first_request)
    history = copy.deepcopy(first['input'])
    schemas = {tool['name']: tool['parameters'] for tool in first['tools']}
    attempts, tools, events = [], [], []
    terminal, usage_complete = None, True
    while terminal is None:
        if not episode.budget_available(for_new_request=True):
            reason = request_withheld_reason(episode) or 'FROZEN_HOST_ADMISSION'
            events.append({'event': 'next_provider_request_withheld', 'reason': reason})
            terminal = 'BUDGET_EXHAUSTED'
            break
        ordinal = len(attempts) + 1
        body = first_bytes if ordinal == 1 else frozen.encoded(
            frozen.continuation(first, history, episode.usage))
        response, receipt = provider.request(body, folder, ordinal,
            BUDGET['wall_seconds'] - (time.monotonic() - episode.started))
        attempts.append(receipt)
        usage = receipt['usage']
        if usage is None:
            episode.usage['provider_requests'] += 1
            usage_complete = False
        else:
            episode.record_provider_usage(usage['total_tokens'], usage['output_tokens'])
        events.append({'event': 'response_received', 'response_ordinal': ordinal,
                       'http_status': receipt['http_status'], 'status': response.get('status'),
                       'usage_recorded': usage is not None})
        if receipt['http_status'] == 400:
            terminal = 'HOLD_RESPONSES_REQUEST_CONTRACT_400'; break
        if receipt['http_status'] != 200 or receipt['transport_exception_type']:
            terminal = 'PROVIDER_TRANSPORT_TERMINATED'; break
        if usage is None:
            terminal = 'UNKNOWN_USAGE_FAIL_CLOSED'; break
        if response.get('model') != 'gpt-5.6-luna' or not response.get('id') or not isinstance(response.get('output'), list):
            terminal = 'PROVIDER_RESPONSE_CONTRACT'; break
        frozen.append_output(history, response)
        calls = [item for item in response['output'] if item.get('type') == 'function_call']
        if response.get('status') != 'completed':
            for call in calls:
                events.append({'event': 'action_received', 'response_ordinal': ordinal,
                               'call_id': call.get('call_id'), 'name': call.get('name')})
            withhold(events, calls, 0, 'INCOMPLETE_RESPONSE', ordinal)
            terminal = 'MODEL_RESPONSE_' + str(response.get('status', 'UNKNOWN')).upper(); break
        if not calls:
            terminal = 'MODEL_STOPPED_WITHOUT_COMMIT'; break
        stopped = drain_returned_actions(episode, calls, schemas, ordinal, history,
                                         tools, events, folder)
        if stopped == 'COMMITTED':
            terminal = 'COMMITTED'; break
        if stopped:
            terminal = 'RETURNED_ACTION_BATCH_STOPPED_' + stopped; break
        if not episode.budget_available(for_new_request=True):
            reason = request_withheld_reason(episode) or 'FROZEN_HOST_ADMISSION'
            events.append({'event': 'next_provider_request_withheld', 'reason': reason})
            terminal = 'BUDGET_EXHAUSTED'; break
    totals = dict(episode.usage)
    if not usage_complete:
        totals.update(total_tokens=None, output_tokens=None)
    return {'terminal': terminal, 'attempts': attempts, 'tools': tools,
            'action_delivery_events': events, 'usage': totals,
            'known_usage_subtotal': dict(episode.usage), 'usage_complete': usage_complete,
            'input_history': history, 'wall_seconds': time.monotonic() - episode.started,
            'committed': episode.committed}
