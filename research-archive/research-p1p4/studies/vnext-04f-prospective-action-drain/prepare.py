"""Freeze pair-identical M-arm inputs and run native zero-model preflight."""
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FROZEN = REPO / 'studies/vnext-04b-fresh-recovery-snapshot'
RESPONSES = REPO / 'studies/vnext-04b-responses-amendment-01'
DRAIN = REPO / 'studies/vnext-04e-post-response-action-drain'
sys.path.insert(0, str(FROZEN))
sys.path.insert(0, str(RESPONSES))
from harness import digest, encoded, files, read, save  # noqa: E402
from session import Episode  # noqa: E402
from adapter import convert  # noqa: E402

BASE_HEAD = 'a8cc3f7329c7c34c23a9f2f0e73c39d4e022f969'
CORE_SHA = '6dfddceed84f5024d546f07c2f462557ecbb9360'
BINARY_SHA = '5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--core', required=True, type=Path)
    parser.add_argument('--private', required=True, type=Path)
    parser.add_argument('--wire', required=True, type=Path)
    args = parser.parse_args()
    core, private, wire = args.core.resolve(), args.private.resolve(), args.wire.resolve()
    assert hashlib.sha256((core / 'alva/target/release/alva.exe').read_bytes()).hexdigest() == BINARY_SHA
    manifest = read(FROZEN / 'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    assert files(private) == manifest
    bindings = [b for b in read(RESPONSES / 'freeze/AMENDMENT-01.json')['bindings'] if b['arm'] == 'M']
    assert len(bindings) == len({b['case_id'] for b in bindings}) == 96
    bindings.sort(key=lambda b: b['ordinal'])
    schedule, frozen_bindings = [], []
    with tempfile.TemporaryDirectory(prefix='alva-04f-preflight-') as temp:
        for pair_index, binding in enumerate(bindings, 1):
            case = private / 'cases' / binding['case_id']
            prefix = f'cases/{binding["case_id"]}/'
            expected = {k[len(prefix):]: v for k, v in manifest.items() if k.startswith(prefix)}
            body = (wire / binding['wire_path']).read_bytes()
            assert digest(body) == binding['responses_wire_sha256']
            request = json.loads(body)
            assert request['model'] == 'gpt-5.6-luna' and request['reasoning'] == {'effort': 'high'}
            assert request['parallel_tool_calls'] is False
            assert 'read_boundary_recovery_snapshot' not in {t['name'] for t in request['tools']}
            assert b'"OLD"' not in body and b'"DRAIN"' not in body
            episode = Episode(core, case, Path(temp) / f'{pair_index:03d}', 'M', expected)
            try:
                assert convert(episode.first_request) == request
            finally:
                episode.close()
            order = ('OLD', 'DRAIN') if pair_index % 2 else ('DRAIN', 'OLD')
            for policy in order:
                schedule.append({'ordinal': len(schedule) + 1, 'pair_index': pair_index,
                    'task_id': binding['task_id'], 'case_id': binding['case_id'],
                    'direction': binding['direction'], 'policy': policy,
                    'control': binding['control']})
                frozen_bindings.append({'ordinal': len(frozen_bindings) + 1,
                    'pair_index': pair_index, 'policy': policy, 'case_id': binding['case_id'],
                    'wire_path': binding['wire_path'],
                    'first_request_sha256': binding['responses_wire_sha256']})
    assert len(schedule) == 192
    assert sum(r['policy'] == 'OLD' for r in schedule) == sum(r['policy'] == 'DRAIN' for r in schedule) == 96
    for pair_index in range(1, 97):
        pair = [b for b in frozen_bindings if b['pair_index'] == pair_index]
        assert len(pair) == 2 and pair[0]['first_request_sha256'] == pair[1]['first_request_sha256']
    save(HERE / 'freeze/SCHEDULE.json', schedule)
    save(HERE / 'freeze/REQUEST-BINDINGS.json', frozen_bindings)
    sources = {p.relative_to(REPO).as_posix(): digest(p.read_bytes()) for p in (
        RESPONSES / 'run_responses.py', RESPONSES / 'adapter.py', FROZEN / 'session.py',
        DRAIN / 'action_drain.py', HERE / 'run.py', HERE / 'protocol.md')}
    save(HERE / 'freeze/ZERO-MODEL-PREFLIGHT.json', {'status': 'PASS',
        'case_boundaries': 96, 'episodes': 192, 'pair_identical_first_requests': 96,
        'snapshot_tool_occurrences': 0, 'policy_label_occurrences_in_input': 0,
        'model_calls_executed': 0, 'core_sha': CORE_SHA, 'binary_sha256': BINARY_SHA,
        'private_files_verified': len(manifest)})
    save(HERE / 'freeze/EXECUTOR-FREEZE.json', {'schema': 'alva.vnext04f.executor.v1',
        'base_head': BASE_HEAD, 'model': 'gpt-5.6-luna', 'reasoning': 'high',
        'policies': ['OLD', 'DRAIN'], 'model_visible_arm': 'M',
        'episodes': 192, 'case_concurrency': 1, 'automatic_retries': 0,
        'replacements': 0, 'budget_resets': 0, 'source_hashes': sources,
        'model_calls_before_execution': 0, 'execution': 'NOT_STARTED'})
    print(json.dumps({'status': 'PASS', 'cases': 96, 'episodes': 192,
                      'model_calls_executed': 0}, sort_keys=True))


if __name__ == '__main__':
    main()
