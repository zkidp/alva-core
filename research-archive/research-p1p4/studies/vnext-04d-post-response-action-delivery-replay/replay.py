"""Replay one already-returned, undispatched 04B call per affected episode."""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = REPO / 'studies/vnext-04b-fresh-recovery-snapshot'
RESPONSES = REPO / 'studies/vnext-04b-responses-amendment-01'
PROVIDER = REPO / 'studies/vnext-04b-provider-execution'
ARCHIVE_SHA = 'd315ef171ec8eefae8c4a8861a1d092bab803f310622cec025bd37fc27715d71'
CORE_SHA = '6dfddceed84f5024d546f07c2f462557ecbb9360'
BINARY_SHA = '5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba'

sys.path.insert(0, str(SOURCE))
from harness import authority, digest, files, graph  # noqa: E402
from session import Episode  # noqa: E402
from analysis.evaluator import evaluate  # noqa: E402

spec = importlib.util.spec_from_file_location('frozen_provider_helpers', PROVIDER / 'run.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))


def stage(name):
    if name.startswith('inspect_') or name in ('resolve_entity', 'describe_operation'):
        return 'I'
    if name in {'create_literal', 'create_reference', 'create_call', 'create_binary', 'create_if',
                'replace_expression', 'change_field', 'rename_entity', 'add_param', 'add_call_arg'}:
        return 'M'
    if name == 'check_transaction':
        return 'C'
    if name == 'commit_transaction':
        return 'K'
    if name == 'read_boundary_recovery_snapshot':
        return 'S'
    return 'O'


def classify(kind, result):
    if kind == 'I':
        return 'INSPECTION_SUCCEEDED' if result.get('ok') else 'INSPECTION_FAILED'
    if kind == 'M':
        accepted = result.get('ok') and result.get('execution', {}).get('state') == 'mutation_staged'
        return 'MUTATION_ACCEPTED' if accepted else 'MUTATION_REJECTED'
    if kind == 'C':
        return 'CHECK_PASSED' if result.get('ok') else 'CHECK_FAILED'
    if kind == 'K':
        return 'COMMIT_SUCCEEDED' if result.get('ok') else 'COMMIT_FAILED'
    if kind == 'S':
        return 'SNAPSHOT_READ_SUCCEEDED' if result.get('ok') else 'SNAPSHOT_READ_FAILED'
    return 'OTHER_SUCCEEDED' if result.get('ok') else 'OTHER_FAILED'


def drain_dispatch(episode, name, arguments):
    """Use the frozen dispatcher while excluding completed provider usage from its gate."""
    preserved = {k: episode.usage[k] for k in ('provider_requests', 'total_tokens', 'output_tokens')}
    episode.usage.update(provider_requests=0, total_tokens=0, output_tokens=0)
    try:
        return episode.dispatch(name, arguments)
    finally:
        episode.usage.update(preserved)


def zip_workspace_hashes(z, names, ordinal):
    prefix = f'episodes/{ordinal:03d}/workspace/'
    return {n[len(prefix):]: hashlib.sha256(z.read(n)).hexdigest()
            for n in names if n.startswith(prefix) and not n.endswith('/')}


def load_episode(z, names, ordinal):
    prefix = f'episodes/{ordinal:03d}'
    result = json.loads(z.read(prefix + '/result.json'))
    assert result['identity']['ordinal'] == ordinal and result['operative'] is True
    calls, by_attempt = [], defaultdict(list)
    for row in result['tools']:
        by_attempt[row['response_ordinal']].append(row)
    for i, receipt in enumerate(result['attempts'], 1):
        base = f'{prefix}/attempts/{i:03d}'
        assert json.loads(z.read(base + '.receipt.json')) == receipt
        raw = z.read(base + '.response.raw')
        assert hashlib.sha256(raw).hexdigest() == receipt['response_sha256']
        response = json.loads(raw)
        response_calls = [x for x in response.get('output', [])
                          if isinstance(x, dict) and x.get('type') == 'function_call']
        rows = by_attempt[i]
        for row, call in zip(rows, response_calls):
            assert row['tool_call_id'] == call['call_id'] and row['name'] == call['name']
            assert row['arguments'] == json.loads(call['arguments'])
        calls.extend(response_calls[len(rows):])
    if not calls:
        return result, None, None, None
    assert result['terminal'] == 'BUDGET_EXHAUSTED' and len(calls) == 1
    first = json.loads(z.read(prefix + '/attempts/001.request.json'))
    schemas = {t['name']: t['parameters'] for t in first['tools']}
    call = calls[0]
    name, arguments, invalid = old.tool_arguments({'function': call}, schemas)
    return result, name, arguments, invalid


def exact_reconstruction(episode, result):
    grouped = defaultdict(list)
    for row in result['tools']:
        grouped[row['response_ordinal']].append(row)
    for ordinal, receipt in enumerate(result['attempts'], 1):
        usage = receipt['usage']
        assert usage is not None
        episode.record_provider_usage(usage['total_tokens'], usage['output_tokens'])
        for expected in grouped[ordinal]:
            before = len(episode.agent.history)
            if expected['invalid_arguments']:
                episode.usage['tool_calls'] += 1
                actual = {'ok': False, 'error_code': expected['invalid_arguments']}
                native = []
            else:
                actual = episode.dispatch(expected['name'], expected['arguments'])
                native = copy.deepcopy(episode.agent.history[before:])
            assert actual == expected['result'], (result['identity']['ordinal'], expected['name'])
            assert native == expected['native_records'], (result['identity']['ordinal'], expected['name'], 'native')
    assert episode.usage == result['known_usage_subtotal'] == result['usage']


def replay_one(z, names, result, name, arguments, invalid, core, private, out, manifest, task):
    identity = result['identity']
    ordinal = identity['ordinal']
    folder = out / 'episodes' / f'{ordinal:03d}'
    case_dir = private / 'cases' / identity['case_id']
    prefix = f'cases/{identity["case_id"]}/'
    expected = {k[len(prefix):]: v for k, v in manifest.items() if k.startswith(prefix)}
    episode = Episode(core, case_dir, folder / 'workspace', identity['arm'], expected)
    try:
        exact_reconstruction(episode, result)
        before = authority(episode.scratch)
        assert before == result['final_authority']
        assert files(episode.scratch) == zip_workspace_hashes(z, names, ordinal)
        usage_before = copy.deepcopy(episode.usage)
        native_before = len(episode.agent.history)
        if invalid:
            episode.usage['tool_calls'] += 1
            action = {'ok': False, 'error_code': invalid}
        else:
            action = drain_dispatch(episode, name, arguments)
        native = copy.deepcopy(episode.agent.history[native_before:])
        after = authority(episode.scratch)
        kind = stage(name)
        verifier = None
        if kind == 'K' and action.get('ok'):
            verifier = evaluate(episode.binary, episode.scratch, graph(episode.binary, episode.scratch),
                                task['final_evaluator'])
            episode.complete_from_host_verifier('PASSED' if verifier['joint_correctness'] else 'FAILED')
        private_row = {'identity': identity, 'source_terminal': result['terminal'],
            'source_final_authority': result['final_authority'], 'reconstruction_exact': True,
            'source_usage': usage_before, 'received_call': {'name': name, 'arguments': arguments,
            'invalid_arguments': invalid}, 'action_result': action, 'native_records': native,
            'authority_before': before, 'authority_after': after, 'committed': episode.committed,
            'commit_verifier': verifier, 'model_calls_executed': 0}
        save(folder / 'record.json', private_row)
        public = {'ordinal': ordinal, 'task_id': identity['task_id'],
            'family': identity['task_id'].split('-')[0], 'direction': identity['direction'],
            'arm': identity['arm'], 'control': identity['control'], 'stage': kind,
            'arguments_valid': invalid is None, 'classification': classify(kind, action),
            'ok': bool(action.get('ok')), 'error_code': action.get('error_code'),
            'native_calls_metered': episode.usage['tool_calls'] - usage_before['tool_calls'],
            'authority_changed': after != before, 'committed': episode.committed,
            'commit_joint_correct': verifier['joint_correctness'] if verifier else None,
            'reconstruction_exact': True}
        return public
    finally:
        episode.close()


def deterministic_zip(root, target):
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted(p for p in root.rglob('*') if p.is_file()):
            info = zipfile.ZipInfo(path.relative_to(root).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def aggregate(rows):
    def counts(part):
        return {'episodes': len(part),
            'stage_counts': dict(sorted(Counter(r['stage'] for r in part).items())),
            'classification_counts': dict(sorted(Counter(r['classification'] for r in part).items())),
            'ok': sum(r['ok'] for r in part), 'authority_changed': sum(r['authority_changed'] for r in part),
            'committed': sum(r['committed'] for r in part),
            'commit_joint_correct': sum(r['commit_joint_correct'] is True for r in part)}
    return {'overall': counts(rows),
        'by_arm': {arm: counts([r for r in rows if r['arm'] == arm]) for arm in ('M', 'M+Csnap')},
        'by_family': {family: counts([r for r in rows if r['family'] == family])
                      for family in sorted({r['family'] for r in rows})},
        'by_stage': {kind: counts([r for r in rows if r['stage'] == kind])
                     for kind in ('I', 'M', 'C', 'K') if any(r['stage'] == kind for r in rows)}}


def report(summary):
    o = summary['overall']
    lines = ['# VNext-04D post-response action-delivery replay', '',
        'All 93 received-but-undispatched 04B calls were replayed from an exact reconstructed boundary with zero model calls. Original 04B outcomes remain unchanged.', '',
        '## Overall', '', '| Measure | Count |', '| --- | ---: |',
        f'| Episodes reconstructed exactly | {o["episodes"]} |',
        f'| Delivered call returned ok | {o["ok"]} |',
        f'| Authority changed | {o["authority_changed"]} |',
        f'| Commit succeeded | {o["committed"]} |',
        f'| Commit succeeded and joint verifier passed | {o["commit_joint_correct"]} |', '',
        '## Direct action outcomes', '', '| Outcome | Count |', '| --- | ---: |']
    for name, count in o['classification_counts'].items():
        lines.append(f'| {name} | {count} |')
    lines += ['', '## Stage denominators', '', '| Stage | Returned calls | Successful direct result | Commit joint-correct |',
              '| --- | ---: | ---: | ---: |']
    for kind, data in summary['by_stage'].items():
        lines.append(f'| {kind} | {data["episodes"]} | {data["ok"]} | {data["commit_joint_correct"]} |')
    lines += ['', 'An inspection, accepted mutation, or passed check is not task completion. Only a delivered commit that succeeds and passes the unchanged host verifier directly demonstrates one-call completion at this boundary.', '',
        'This replay bypasses only the completed provider request/token admission component for the already-returned call. It is counterfactual developmental evidence, not a revised 04B result and not a prospective estimate of a shipped policy. No next model request was made.']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--private-freeze', required=True, type=Path)
    parser.add_argument('--core', required=True, type=Path)
    parser.add_argument('--private-output', required=True, type=Path)
    parser.add_argument('--public-output', required=True, type=Path)
    args = parser.parse_args()
    archive, private, core = args.archive.resolve(), args.private_freeze.resolve(), args.core.resolve()
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    assert subprocess.check_output(['git', '-C', str(core), 'rev-parse', 'HEAD'], text=True).strip() == CORE_SHA
    assert hashlib.sha256((core / 'alva/target/release/alva.exe').read_bytes()).hexdigest() == BINARY_SHA
    frozen_manifest = read(SOURCE / 'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    actual_private = files(private)
    assert actual_private == frozen_manifest
    tasks = {t['task_id']: t for t in read(private / 'inputs/universe.json')}
    args.private_output.mkdir(parents=True, exist_ok=False)
    args.public_output.mkdir(parents=True, exist_ok=False)
    rows = []
    with zipfile.ZipFile(archive) as z:
        names = set(z.namelist())
        assert z.testzip() is None and len(names) == 10853
        for ordinal in range(1, 193):
            result, name, arguments, invalid = load_episode(z, names, ordinal)
            if name is None:
                continue
            row = replay_one(z, names, result, name, arguments, invalid, core, private,
                             args.private_output, frozen_manifest, tasks[result['identity']['task_id']])
            rows.append(row)
    assert len(rows) == 93 and Counter(r['stage'] for r in rows) == {'I': 44, 'M': 39, 'C': 6, 'K': 4}
    save(args.private_output / 'EXECUTION.json', {'source_archive_sha256': ARCHIVE_SHA,
        'core_sha': CORE_SHA, 'binary_sha256': BINARY_SHA, 'episodes': 93,
        'model_calls_executed': 0, 'next_provider_requests': 0})
    private_files = files(args.private_output)
    archive_out = args.private_output.parent / 'VNEXT-04D-POST-RESPONSE-ACTION-REPLAY.zip'
    deterministic_zip(args.private_output, archive_out)
    with zipfile.ZipFile(archive_out) as z:
        assert z.testzip() is None
        zip_files = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
    assert zip_files == private_files
    summary = aggregate(rows)
    save(args.public_output / 'REPLAY-ROWS.json', rows)
    save(args.public_output / 'SUMMARY.json', summary)
    (args.public_output / 'REPORT.md').write_text(report(summary), 'utf-8', newline='\n')
    save(args.public_output / 'VALIDATION.json', {'status': 'PASS', 'episodes': 93,
        'source_archive_sha256': ARCHIVE_SHA, 'source_entries_verified': 10853,
        'private_freeze_files_verified': len(frozen_manifest), 'core_sha': CORE_SHA,
        'binary_sha256': BINARY_SHA, 'reconstructions_exact': 93,
        'received_calls_delivered': 93, 'next_provider_requests': 0,
        'model_calls_executed': 0, 'private_archive_name': archive_out.name,
        'private_archive_sha256': hashlib.sha256(archive_out.read_bytes()).hexdigest(),
        'private_archive_files': len(zip_files)})
    print(json.dumps({'status': 'PASS', 'summary': summary['overall']}, sort_keys=True))


if __name__ == '__main__':
    main()
