"""Sequential prospective OLD-vs-DRAIN execution; one frozen M input per pair."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FROZEN = REPO / 'studies/vnext-04b-fresh-recovery-snapshot'
RESPONSES = REPO / 'studies/vnext-04b-responses-amendment-01'
DRAIN = REPO / 'studies/vnext-04e-post-response-action-drain'
sys.path.insert(0, str(FROZEN))
sys.path.insert(0, str(RESPONSES))
sys.path.insert(0, str(DRAIN))
from harness import authority, digest, files, graph, read, save  # noqa: E402
from session import Episode  # noqa: E402
from analysis.evaluator import evaluate  # noqa: E402
from action_drain import execute_loop as drain_loop  # noqa: E402

spec = importlib.util.spec_from_file_location('frozen_04b_runner', RESPONSES / 'run_responses.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
old_loop = old.execute_loop


def verify_freeze(core, private, wire):
    assert digest((core / 'alva/target/release/alva.exe').read_bytes()) == read(
        HERE / 'freeze/ZERO-MODEL-PREFLIGHT.json')['binary_sha256']
    manifest = read(FROZEN / 'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    assert files(private) == manifest
    schedule = read(HERE / 'freeze/SCHEDULE.json')
    bindings = read(HERE / 'freeze/REQUEST-BINDINGS.json')
    assert len(schedule) == len(bindings) == 192
    for row, binding in zip(schedule, bindings):
        assert row['ordinal'] == binding['ordinal'] and row['policy'] == binding['policy']
        body = (wire / binding['wire_path']).read_bytes()
        assert digest(body) == binding['first_request_sha256']
    return schedule, bindings, manifest


def run_episode(row, binding, core, private, wire, output, manifest, provider, task):
    folder = output / 'episodes' / f'{row["ordinal"]:03d}'
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / 'identity.json', row)
    case = private / 'cases' / row['case_id']
    prefix = f'cases/{row["case_id"]}/'
    expected = {k[len(prefix):]: v for k, v in manifest.items() if k.startswith(prefix)}
    body = (wire / binding['wire_path']).read_bytes()
    assert digest(body) == binding['first_request_sha256']
    episode = Episode(core, case, folder / 'workspace', 'M', expected)
    try:
        loop = old_loop if row['policy'] == 'OLD' else drain_loop
        result = loop(episode, body, provider, folder)
        evaluation = evaluate(episode.binary, episode.scratch,
            graph(episode.binary, episode.scratch), task['final_evaluator'])
        if episode.committed:
            episode.complete_from_host_verifier('PASSED' if evaluation['joint_correctness'] else 'FAILED')
        result.update(identity=row, evaluator=evaluation, verification=episode.verification,
            final_authority=authority(episode.scratch), first_request_binding=binding,
            native_history=episode.agent.history, host_recovery_events=episode.loop.events,
            evidence_wave='VNEXT_04F_PROSPECTIVE_OLD_VS_DRAIN', operative=True,
            model_visible_arm='M')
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
    core, private, wire, output = (getattr(args, n).resolve()
        for n in ('core', 'private', 'wire', 'output'))
    schedule, bindings, manifest = verify_freeze(core, private, wire)
    head = subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip()
    branch = subprocess.check_output(['git', '-C', str(REPO), 'branch', '--show-current'], text=True).strip()
    assert not subprocess.check_output(['git', '-C', str(REPO), 'status', '--porcelain'], text=True).strip()
    remote = subprocess.check_output(['git', '-C', str(REPO), 'ls-remote', 'origin',
                                      'refs/heads/' + branch], text=True).split()[0]
    assert remote == head
    tasks = {t['task_id']: t for t in read(private / 'inputs/universe.json')}
    provider = old.Provider(old.old.load_key(args.key_file.resolve()))
    output.mkdir(parents=True, exist_ok=False)
    save(output / 'EXECUTION-START.json', {'execution_head': head, 'origin_equals_head': True,
        'executor_freeze_sha256': digest((HERE / 'freeze/EXECUTOR-FREEZE.json').read_bytes()),
        'started_unix': time.time(), 'planned_episodes': 192, 'case_concurrency': 1,
        'automatic_retries': 0, 'replacements': 0, 'budget_resets': 0})
    for row, binding in zip(schedule, bindings):
        result = run_episode(row, binding, core, private, wire, output, manifest, provider,
                             tasks[row['task_id']])
        print(json.dumps({'ordinal': row['ordinal'], 'policy': row['policy'],
            'terminal': result['terminal'], 'provider_attempts': len(result['attempts'])}), flush=True)
        if old.stop_wave(result):
            save(output / 'EXECUTION-STOP.json', {'status': 'HOLD_RESPONSES_REQUEST_CONTRACT_400',
                'ordinal': row['ordinal'], 'remaining_slots_not_started': 192 - row['ordinal'],
                'automatic_retries': 0, 'action': 'STOP_NO_FURTHER_REQUESTS'})
            return 2
    save(output / 'EXECUTION-COMPLETE.json', {'episodes': 192,
        'ended_unix': time.time(), 'status': 'ALL_EPISODES_TERMINATED'})
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
