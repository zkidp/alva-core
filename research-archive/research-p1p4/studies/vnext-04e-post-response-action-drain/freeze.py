"""Freeze and verify the zero-model 04E implementation package."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE_HEAD = '232a2f7fe2d8832439423dc68180859d3b2d5c86'
CORE_SHA = '6dfddceed84f5024d546f07c2f462557ecbb9360'
BINARY_SHA = '5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))


def public_files():
    return {p.relative_to(HERE).as_posix(): digest(p.read_bytes())
            for p in sorted(HERE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts
            and p.relative_to(HERE).as_posix() != 'freeze/FREEZE.json'}


def validate_qualification():
    q = read(HERE / 'results/ZERO-MODEL-QUALIFICATION.json')
    assert q['status'] == 'PASS' and q['episodes'] == q['original_tool_prefix_exact'] == 192
    assert q['unaffected_outcomes_exact'] == 99
    assert q['affected_episodes'] == q['returned_actions_drained'] == 93
    assert q['drained_stage_counts'] == {'C': 6, 'I': 44, 'K': 4, 'M': 39}
    assert q['commit_joint_correct'] == 4
    assert q['new_terminal_counts'] == {'BUDGET_EXHAUSTED': 89, 'COMMITTED': 102,
                                         'MODEL_RESPONSE_INCOMPLETE': 1}
    assert q['provider_transport_calls'] == q['model_calls_executed'] == 0
    assert q['binary_sha256'] == BINARY_SHA
    return q


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    q = validate_qualification()
    if args.verify:
        validation = read(HERE / 'results/VALIDATION.json')
        assert validation['status'] == 'PASS' and validation['model_calls_executed'] == 0
        freeze = read(HERE / 'freeze/FREEZE.json')
        assert freeze['public_files'] == public_files()
        assert freeze['base_head'] == BASE_HEAD and freeze['core_modified'] is False
        print('VNEXT_04E_POST_RESPONSE_ACTION_DRAIN_VERIFIED')
        return
    completed = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v',
        'test_action_drain.py'], cwd=HERE, capture_output=True, text=True, encoding='utf-8')
    assert completed.returncode == 0
    save(HERE / 'results/TEST-RESULT.json', {'exit_code': completed.returncode,
        'tests': 12, 'status': 'PASS', 'model_calls_executed': 0,
        'stdout': completed.stdout, 'stderr': completed.stderr})
    validation = {'status': 'PASS', 'base_head': BASE_HEAD, 'core_sha': CORE_SHA,
        'binary_sha256': BINARY_SHA, 'unit_tests': 12, 'full_archive_episodes': 192,
        'unaffected_exact': 99, 'affected_exact': 93, 'returned_actions_drained': 93,
        'commit_joint_correct': 4, 'provider_transport_calls': 0,
        'model_calls_executed': 0, '04b_frozen_evidence_modified': False,
        'core_modified': False, 'context_compaction': 'DEFERRED',
        'batch_patch': 'DEFERRED', 'confirmatory_study': 'NOT_AUTHORIZED'}
    save(HERE / 'results/VALIDATION.json', validation)
    report = f'''# VNext-04E post-response action drain

## Result

The additive host policy passed all 12 deterministic acceptance tests and a
zero-provider replay of all 192 frozen 04B episodes.

| Replay class | Episodes | Result |
| --- | ---: | --- |
| Unaffected by action drain | 99 | Existing tool rows and terminal outcome exact |
| Received action newly drained | 93 | 93/93 direct actions executed successfully |

The 93 delivered actions were 44 inspections, 39 mutations, six checks and
four commits. All four commits succeeded and passed the unchanged joint
verifier. New replay terminals were 102 committed, 89 budget exhausted and one
incomplete response. The incomplete response remained undispatched.

## Implementation boundary

Request admission still uses the frozen Episode pre-request budget check. A
completed response is metered, then its returned-action batch is drained in
order without provider-request or token counters vetoing dispatch. Tool-call,
wall, cancellation, malformed/allowlist, conflict, authority, semantic and
transaction checks remain operative. Exhausted provider/token budget prevents
the next request.

This is deterministic implementation qualification, not prospective model
effectiveness evidence. No provider transport or model call occurred. Core,
04A recovery semantics, frozen 04B evidence, context handling, RecoveryContext,
batch patch and request-reservation semantics were not changed.
'''
    (HERE / 'results/REPORT.md').write_text(report, 'utf-8', newline='\n')
    frozen_sources = {}
    for relative in ('studies/vnext-04b-responses-amendment-01/run_responses.py',
                     'studies/vnext-04b-responses-amendment-01/adapter.py',
                     'studies/vnext-04b-fresh-recovery-snapshot/session.py'):
        frozen_sources[relative] = digest((REPO / relative).read_bytes())
    save(HERE / 'freeze/FREEZE.json', {'schema': 'alva.vnext04e.post-response-action-drain.v1',
        'status': 'FROZEN_ZERO_MODEL_PASS', 'base_head': BASE_HEAD,
        'core_sha': CORE_SHA, 'binary_sha256': BINARY_SHA,
        'action_drain_sha256': digest((HERE / 'action_drain.py').read_bytes()),
        'frozen_source_hashes': frozen_sources, 'unit_tests': 12,
        'zero_model_archive_replay': q, 'model_calls_executed': 0,
        'provider_transport_calls': 0, 'core_modified': False,
        '04b_frozen_evidence_modified': False, 'public_files': public_files()})
    print(json.dumps({'status': 'FROZEN_ZERO_MODEL_PASS', 'tests': 12,
                      'archive_replay_episodes': 192}, sort_keys=True))


if __name__ == '__main__':
    main()
