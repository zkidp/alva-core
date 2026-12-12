"""Amendment 01: sequential, no-retry Responses transport; frozen native Episode."""
from __future__ import annotations
import argparse
import copy
import importlib.util
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('frozen_transport_helpers',
    HERE.parent / 'vnext-04b-provider-execution/run.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from adapter import VERSION, convert, continuation, append_output, usage_of, stop_wave
from harness import digest, encoded, files, read, save, graph, authority
from session import Episode
from qualify import BUDGET, CORE_SHA
from analysis.evaluator import evaluate
FROZEN = old.FROZEN
ENDPOINT = 'https://api.openai.com/v1/responses'


class Provider:
    def __init__(self, key):
        self.key = key
        self.opener = urllib.request.build_opener(old.NoRedirect())

    def request(self, body, folder, ordinal, timeout):
        prefix = folder / 'attempts' / f'{ordinal:03d}'
        old.exclusive(prefix.with_suffix('.request.json'), body)
        save(prefix.with_suffix('.started.json'), {'ordinal': ordinal,
             'request_sha256': digest(body), 'started_unix': time.time(),
             'endpoint': ENDPOINT, 'attempt': 1, 'status': 'PENDING'})
        request = urllib.request.Request(ENDPOINT, data=body, method='POST',
            headers={'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json'})
        started = time.monotonic()
        raw = status = error = None
        headers = {}
        try:
            with self.opener.open(request, timeout=max(0.001, timeout)) as response:
                raw = response.read()
                status = response.status
                headers = {k: v for k, v in response.headers.items() if k.lower() in
                           ('x-request-id', 'openai-processing-ms', 'content-type')}
        except urllib.error.HTTPError as exc:
            status = exc.code
            raw = exc.read()
            headers = {k: v for k, v in exc.headers.items() if k.lower() in ('x-request-id', 'content-type')}
        except Exception as exc:
            error = type(exc).__name__
        if raw is not None:
            old.exclusive(prefix.with_suffix('.response.raw'), raw)
        try:
            value = json.loads(raw) if raw is not None else {}
            if not isinstance(value, dict):
                value = {}
        except (ValueError, UnicodeError):
            value = {}
        metadata = {'ordinal': ordinal, 'http_status': status, 'transport_exception_type': error,
            'request_sha256': digest(body), 'response_sha256': digest(raw) if raw is not None else None,
            'response_id': value.get('id'), 'response_model': value.get('model'),
            'response_status': value.get('status'), 'usage': usage_of(value),
            'response_headers': headers, 'wall_seconds': time.monotonic() - started,
            'finished_unix': time.time(), 'automatic_retries': 0}
        save(prefix.with_suffix('.receipt.json'), metadata)
        return value, metadata


def execute_loop(episode, first_bytes, provider, folder):
    first = json.loads(first_bytes)
    assert first == convert(episode.first_request)
    history = copy.deepcopy(first['input'])
    schemas = {t['name']: t['parameters'] for t in first['tools']}
    attempts, tools = [], []
    terminal = None
    usage_complete = True
    while terminal is None:
        if not episode.budget_available(for_new_request=True):
            terminal = 'BUDGET_EXHAUSTED'
            break
        ordinal = len(attempts) + 1
        body = first_bytes if ordinal == 1 else encoded(continuation(first, history, episode.usage))
        response, receipt = provider.request(body, folder, ordinal,
            BUDGET['wall_seconds'] - (time.monotonic() - episode.started))
        attempts.append(receipt)
        usage = receipt['usage']
        if usage is None:
            episode.usage['provider_requests'] += 1
            usage_complete = False
        else:
            episode.record_provider_usage(usage['total_tokens'], usage['output_tokens'])
        if receipt['http_status'] == 400:
            terminal = 'HOLD_RESPONSES_REQUEST_CONTRACT_400'
            break
        if receipt['http_status'] != 200 or receipt['transport_exception_type']:
            terminal = 'PROVIDER_TRANSPORT_TERMINATED'
            break
        if usage is None:
            terminal = 'UNKNOWN_USAGE_FAIL_CLOSED'
            break
        if response.get('model') != 'gpt-5.6-luna' or not response.get('id') or not isinstance(response.get('output'), list):
            terminal = 'PROVIDER_RESPONSE_CONTRACT'
            break
        append_output(history, response)
        if response.get('status') != 'completed':
            terminal = 'MODEL_RESPONSE_' + str(response.get('status', 'UNKNOWN')).upper()
            break
        calls = [item for item in response['output'] if item.get('type') == 'function_call']
        if not calls:
            terminal = 'MODEL_STOPPED_WITHOUT_COMMIT'
            break
        for call in calls:
            if not episode.budget_available():
                terminal = 'BUDGET_EXHAUSTED'
                break
            if not isinstance(call.get('call_id'), str) or not call['call_id']:
                terminal = 'PROVIDER_RESPONSE_CONTRACT'
                break
            name, arguments, invalid = old.tool_arguments({'function': call}, schemas)
            before = episode.usage['tool_calls']
            native_before = len(episode.agent.history)
            history_before = len(episode.loop.conversation)
            if invalid:
                episode.usage['tool_calls'] += 1
                result = {'ok': False, 'error_code': invalid}
            else:
                result = episode.dispatch(name, arguments)
                if episode.usage['tool_calls'] == before:
                    episode.usage['tool_calls'] += 1
            transport_result = copy.deepcopy(result)
            if result.get('error_code') == 'E_AEP_CONFLICT':
                transport_result['host_recovery_observations'] = copy.deepcopy(episode.loop.conversation[history_before:])
            history.append({'type': 'function_call_output', 'call_id': call['call_id'],
                            'output': encoded(transport_result).decode('utf-8')})
            row = {'response_ordinal': ordinal, 'tool_call_id': call['call_id'],
                   'name': name, 'arguments': arguments, 'result': result,
                   'transport_result': transport_result, 'invalid_arguments': invalid,
                   'metered_tool_calls': episode.usage['tool_calls'] - before,
                   'native_records': copy.deepcopy(episode.agent.history[native_before:])}
            tools.append(row)
            save(folder / 'tools' / f'{len(tools):03d}.json', row)
            if episode.committed:
                terminal = 'COMMITTED'
                break
    totals = dict(episode.usage)
    if not usage_complete:
        totals.update(total_tokens=None, output_tokens=None)
    return {'terminal': terminal, 'attempts': attempts, 'tools': tools, 'usage': totals,
            'known_usage_subtotal': dict(episode.usage), 'usage_complete': usage_complete,
            'input_history': history, 'wall_seconds': time.monotonic() - episode.started,
            'committed': episode.committed}


def run_episode(row, core, private, wire, output, manifest, provider, task, binding):
    folder = output / 'episodes' / f'{row["ordinal"]:03d}'
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / 'identity.json', row)
    case_dir = private / 'cases' / row['case_id']
    prefix = f'cases/{row["case_id"]}/'
    expected = {k[len(prefix):]: v for k, v in manifest.items() if k.startswith(prefix)}
    body = (wire / binding['wire_path']).read_bytes()
    assert digest(body) == binding['responses_wire_sha256']
    episode = Episode(core, case_dir, folder / 'workspace', row['arm'], expected)
    try:
        result = execute_loop(episode, body, provider, folder)
        evaluation = evaluate(episode.binary, episode.scratch,
            graph(episode.binary, episode.scratch), task['final_evaluator'])
        if episode.committed:
            episode.complete_from_host_verifier('PASSED' if evaluation['joint_correctness'] else 'FAILED')
        result.update(identity=row, evaluator=evaluation, verification=episode.verification,
            final_authority=authority(episode.scratch), first_request_binding=binding,
            native_history=episode.agent.history, host_recovery_events=episode.loop.events,
            evidence_wave='RESPONSES_TRANSPORT_AMENDMENT_01', operative=True)
        save(folder / 'result.json', result)
    except Exception as exc:
        save(folder / 'incident.json', {'type': type(exc).__name__, 'message': str(exc),
            'identity': row, 'action': 'STOP_FOR_HARNESS_DIAGNOSIS', 'no_retry': True})
        raise
    finally:
        episode.close()
    return result


def main():
    parser = argparse.ArgumentParser()
    for name in ('core', 'private', 'wire', 'output', 'key-file'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    core, private, wire, output = (getattr(args, n).resolve() for n in ('core', 'private', 'wire', 'output'))
    from freeze_amendment import verify
    amendment = verify(core, private, wire)
    repo = HERE.parents[1]
    head = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
    branch = subprocess.check_output(['git', '-C', str(repo), 'branch', '--show-current'], text=True).strip()
    assert not subprocess.check_output(['git', '-C', str(repo), 'status', '--porcelain'], text=True).strip()
    remote = subprocess.check_output(['git', '-C', str(repo), 'ls-remote', 'origin', 'refs/heads/' + branch], text=True).split()[0]
    assert remote == head
    manifest = read(FROZEN / 'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    schedule = read(FROZEN / 'freeze/SCHEDULE.json')
    taskmap = {t['task_id']: t for t in read(private / 'inputs/universe.json')}
    provider = Provider(old.load_key(args.key_file))
    output.mkdir(parents=True, exist_ok=False)
    save(output / 'EXECUTION-START.json', {'execution_head': head, 'origin_equals_head': True,
         'amendment_sha256': digest((HERE / 'freeze/AMENDMENT-01.json').read_bytes()),
         'resolver_sha256': digest((HERE / 'freeze/OPERATIVE-RESOLVER.json').read_bytes()),
         'endpoint': ENDPOINT, 'started_unix': time.time(), 'case_concurrency': 1,
         'automatic_retries': 0, 'replacements': 0, 'first_ordinal': 1, 'planned_episodes': 192})
    for row, binding in zip(schedule, amendment['bindings']):
        result = run_episode(row, core, private, wire, output, manifest, provider,
                             taskmap[row['task_id']], binding)
        print(json.dumps({'ordinal': row['ordinal'], 'terminal': result['terminal'],
            'provider_attempts': len(result['attempts']), 'usage_complete': result['usage_complete']}), flush=True)
        if stop_wave(result):
            save(output / 'EXECUTION-STOP.json', {'status': 'HOLD_RESPONSES_REQUEST_CONTRACT_400',
                 'ordinal': row['ordinal'], 'remaining_slots_not_started': 192 - row['ordinal'],
                 'automatic_retries': 0, 'action': 'STOP_NO_FURTHER_REQUESTS'})
            return 2
    save(output / 'EXECUTION-COMPLETE.json', {'episodes': 192, 'ended_unix': time.time(),
                                           'status': 'ALL_EPISODES_TERMINATED'})
    return 0


if __name__ == '__main__':
    sys.exit(main())
