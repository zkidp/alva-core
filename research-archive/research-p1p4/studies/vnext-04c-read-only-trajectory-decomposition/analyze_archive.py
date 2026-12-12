"""Deterministic read-only decomposition of the original 04B ZIP."""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = REPO / 'studies/vnext-04b-responses-amendment-01'
SOURCE_HEAD = 'aa9fcf7efd3dee8a8e1bebd86321be5b34a97506'
ARCHIVE_SHA = 'd315ef171ec8eefae8c4a8861a1d092bab803f310622cec025bd37fc27715d71'


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(encoded(value))


def public_files(root, excluded=('freeze/FREEZE.json',)):
    return {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in sorted(root.rglob('*'))
            if p.is_file() and p.relative_to(root).as_posix() not in excluded}


def verify_sources(archive, historical):
    archive, historical = Path(archive), Path(historical)
    assert archive.name == 'VNEXT-04B-RESPONSES-EXECUTION.zip'
    assert archive.parent == historical.parent and historical.name == 'vnext-04b-execution'
    assert archive.is_file() and historical.is_dir()
    manifest = read(SOURCE / 'results/EVIDENCE-MANIFEST.json')
    assert digest(archive.read_bytes()) == ARCHIVE_SHA == manifest['archive_sha256']
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        assert z.testzip() is None
        assert len(names) == len(set(names)) == manifest['file_count'] == 10853
        assert set(names) == set(manifest['private_files'])
        for name in names:
            assert digest(z.read(name)) == manifest['private_files'][name], name
    old_manifest = read(REPO / 'studies/vnext-04b-provider-execution/results/EVIDENCE-MANIFEST.json')
    actual_old = {p.relative_to(historical).as_posix(): digest(p.read_bytes())
                  for p in sorted(historical.rglob('*')) if p.is_file()}
    assert actual_old == old_manifest['files'] and len(actual_old) == 813
    old_validation = read(REPO / 'studies/vnext-04b-provider-execution/results/INCIDENT-VALIDATION.json')
    old_archive = historical.parent / old_validation['archive_name']
    assert digest(old_archive.read_bytes()) == old_validation['archive_sha256']
    return manifest, old_validation


INSPECTION = {'inspect_project', 'inspect_module', 'inspect_function', 'inspect_entity',
              'inspect_body', 'resolve_entity', 'describe_operation'}
MUTATION = {'create_literal', 'create_reference', 'create_call', 'create_binary', 'create_if',
            'replace_expression', 'change_field', 'rename_entity', 'add_param', 'add_call_arg'}


def stage(name):
    if name in INSPECTION: return 'I'
    if name in MUTATION: return 'M'
    if name == 'check_transaction': return 'C'
    if name == 'commit_transaction': return 'K'
    if name == 'read_boundary_recovery_snapshot': return 'S'
    return 'O'


def collapsed_signature(tools):
    result = []
    for tool in tools:
        value = stage(tool['name'])
        if not result or result[-1] != value:
            result.append(value)
    return ''.join(result) or 'EMPTY'


def first(values):
    return min(values) if values else None


def obligation_class(evaluator):
    flags = [o['passed'] for o in evaluator['obligations']]
    assert len(flags) == 2 and all(type(x) is bool for x in flags)
    if flags == [True, True]: return 'BOTH'
    if flags == [False, False]: return 'NEITHER'
    return 'ONLY_I1' if flags[0] else 'ONLY_I2'


def episode_feature(result):
    tools = result['tools']
    inspections = [t for t in tools if stage(t['name']) == 'I']
    mutations = [t for t in tools if stage(t['name']) == 'M']
    accepted = [t for t in mutations if t['result'].get('execution', {}).get('state') == 'mutation_staged']
    checks = [t for t in tools if stage(t['name']) == 'C']
    good_checks = [t for t in checks if t['result'].get('ok') is True]
    commits = [t for t in tools if stage(t['name']) == 'K']
    successful_commits = [t for t in commits if t['result'].get('ok') is True]
    snapshots = [t for t in tools if stage(t['name']) == 'S']
    first_accepted = first([t['response_ordinal'] for t in accepted])
    before_first = sum(t['response_ordinal'] <= first_accepted for t in inspections) if first_accepted is not None else None
    errors = Counter(t['result'].get('error_code', 'UNKNOWN') for t in tools if not t['result'].get('ok'))
    evaluator = result['evaluator']
    identity = result['identity']
    feature = {k: identity[k] for k in ('ordinal', 'task_id', 'case_id', 'direction', 'arm', 'control')}
    received = result.pop('_received_tool_names')
    undispatched = result.pop('_undispatched_tool_names')
    feature.update(family=identity['task_id'].split('-')[0], terminal=result['terminal'],
        committed=result['committed'], joint_correctness=evaluator['joint_correctness'],
        obligation_class=obligation_class(evaluator), one_sided_intention_loss=evaluator['one_sided_intention_loss'],
        provider_attempts=len(result['attempts']), metered_tool_calls=result['usage']['tool_calls'],
        total_tokens=result['usage']['total_tokens'], output_tokens=result['usage']['output_tokens'],
        wall_seconds=result['wall_seconds'], inspections=len(inspections), mutation_attempts=len(mutations),
        accepted_mutations=len(accepted), rejected_mutations=len(mutations) - len(accepted),
        transaction_checks=len(checks), successful_transaction_checks=len(good_checks),
        commit_attempts=len(commits), successful_commits=len(successful_commits),
        model_function_calls_received=len(received),
        model_function_call_stage_counts=dict(sorted(Counter(stage(name) for name in received).items())),
        undispatched_function_calls=len(undispatched),
        undispatched_function_call_stage_counts=dict(sorted(Counter(stage(name) for name in undispatched).items())),
        snapshot_calls=len(snapshots), distinct_tool_categories=len({stage(t['name']) for t in tools}),
        first_inspection_response_ordinal=first([t['response_ordinal'] for t in inspections]),
        first_mutation_attempt_response_ordinal=first([t['response_ordinal'] for t in mutations]),
        first_accepted_mutation_response_ordinal=first_accepted,
        inspections_before_first_accepted_mutation=before_first,
        first_successful_check_response_ordinal=first([t['response_ordinal'] for t in good_checks]),
        first_commit_attempt_response_ordinal=first([t['response_ordinal'] for t in commits]),
        error_codes=dict(sorted(errors.items())), stage_signature=collapsed_signature(tools))
    assert feature['successful_commits'] == int(result['committed'])
    assert not (result['committed'] and not evaluator['joint_correctness'])
    assert evaluator['one_sided_intention_loss'] == feature['obligation_class'].startswith('ONLY_')
    return feature


def source_episode(z, names, ordinal):
    """Bind result projection to actual receipt, response, request and tool rows."""
    prefix = f'episodes/{ordinal:03d}'
    result = json.loads(z.read(prefix + '/result.json'))
    assert result['identity']['ordinal'] == ordinal
    attempts = len(result['attempts'])
    assert attempts >= 1
    received_names, undispatched_names = [], []
    for attempt in range(1, attempts + 1):
        base = f'{prefix}/attempts/{attempt:03d}'
        assert base + '.request.json' in names and base + '.receipt.json' in names
        receipt = json.loads(z.read(base + '.receipt.json'))
        assert receipt == result['attempts'][attempt - 1]
        assert receipt['request_sha256'] == digest(z.read(base + '.request.json'))
        assert base + '.response.raw' in names
        raw = z.read(base + '.response.raw')
        assert receipt['response_sha256'] == digest(raw)
        response = json.loads(raw)
        calls = [item for item in response.get('output', [])
                 if isinstance(item, dict) and item.get('type') == 'function_call']
        received_names.extend(call['name'] for call in calls)
        rows = [t for t in result['tools'] if t['response_ordinal'] == attempt]
        if response.get('status') == 'completed':
            assert len(rows) <= len(calls)
        else:
            assert not rows  # incomplete output was never dispatched as a tool action
        for row, call in zip(rows, calls):
            assert row['tool_call_id'] == call['call_id'] and row['name'] == call['name']
            assert row['arguments'] == json.loads(call['arguments'])
        if len(rows) < len(calls):
            assert result['terminal'] == 'BUDGET_EXHAUSTED'
            undispatched_names.extend(call['name'] for call in calls[len(rows):])
    assert len([n for n in names if n.startswith(prefix + '/attempts/') and n.endswith('.receipt.json')]) == attempts
    for index, row in enumerate(result['tools'], 1):
        assert json.loads(z.read(f'{prefix}/tools/{index:03d}.json')) == row
    assert len([n for n in names if n.startswith(prefix + '/tools/') and n.endswith('.json')]) == len(result['tools'])
    first = json.loads(z.read(prefix + '/attempts/001.request.json'))
    tool_names = [t['name'] for t in first['tools']]
    assert ('read_boundary_recovery_snapshot' in tool_names) == (result['identity']['arm'] == 'M+Csnap')
    assert {'begin_recovery', 'register_recovery_intent', 'inspect_recovery_context'}.isdisjoint(tool_names)
    assert len(received_names) == len(result['tools']) + len(undispatched_names)
    result['_received_tool_names'] = received_names
    result['_undispatched_tool_names'] = undispatched_names
    return result


def failure_stage(row):
    assert not row['joint_correctness']
    if row['mutation_attempts'] == 0: return 'NO_MUTATION_ATTEMPT'
    if row['accepted_mutations'] == 0: return 'NO_ACCEPTED_MUTATION'
    if row['transaction_checks'] == 0: return 'ACCEPTED_MUTATION_NO_CHECK'
    if row['successful_transaction_checks'] == 0: return 'NO_SUCCESSFUL_CHECK'
    if row['commit_attempts'] == 0: return 'SUCCESSFUL_CHECK_NO_COMMIT_ATTEMPT'
    if not row['committed']: return 'COMMIT_ATTEMPT_NOT_COMMITTED'
    return 'COMMITTED_NOT_JOINT_CORRECT'


def cut(rows):
    n = len(rows)
    assert n
    count = lambda key: sum(bool(r[key]) for r in rows)
    failed = [r for r in rows if not r['joint_correctness']]
    return {'episodes': n, 'stage_funnel': {'started': n, 'inspection': count('inspections'),
        'mutation_attempted': count('mutation_attempts'), 'mutation_accepted': count('accepted_mutations'),
        'check_attempted': count('transaction_checks'), 'check_passed': count('successful_transaction_checks'),
        'commit_attempted': count('commit_attempts'), 'committed': count('committed'),
        'joint_correct': count('joint_correctness')},
        'terminal_counts': dict(sorted(Counter(r['terminal'] for r in rows).items())),
        'failure_terminal_counts': dict(sorted(Counter(r['terminal'] for r in failed).items())),
        'provider_output_boundary': {'episodes_with_undispatched_function_call': sum(r['undispatched_function_calls'] > 0 for r in rows),
            'undispatched_function_calls': sum(r['undispatched_function_calls'] for r in rows),
            'undispatched_stage_counts': dict(sorted(sum((Counter(r['undispatched_function_call_stage_counts']) for r in rows), Counter()).items()))},
        'obligation_class_counts': dict(sorted(Counter(r['obligation_class'] for r in rows).items())),
        'failure_obligation_class_counts': dict(sorted(Counter(r['obligation_class'] for r in failed).items())),
        'failure_stage_counts': dict(sorted(Counter(failure_stage(r) for r in failed).items())),
        'totals': {key: sum(r[key] for r in rows) for key in ('provider_attempts', 'metered_tool_calls',
            'total_tokens', 'output_tokens', 'model_function_calls_received', 'undispatched_function_calls',
            'inspections', 'mutation_attempts', 'accepted_mutations',
            'rejected_mutations', 'transaction_checks', 'successful_transaction_checks', 'commit_attempts')},
        'means': {key: sum(r[key] for r in rows) / n for key in ('provider_attempts', 'metered_tool_calls',
            'total_tokens', 'output_tokens', 'wall_seconds', 'inspections', 'mutation_attempts',
            'accepted_mutations', 'transaction_checks')},
        'first_accepted_mutation': nullable_summary(rows, 'first_accepted_mutation_response_ordinal'),
        'inspections_before_first_accepted_mutation': nullable_summary(rows, 'inspections_before_first_accepted_mutation')}


def nullable_summary(rows, key):
    values = [r[key] for r in rows if r[key] is not None]
    return {'available': len(values), 'missing': len(rows) - len(values),
            'mean_when_available': sum(values) / len(values) if values else None,
            'min': min(values) if values else None, 'max': max(values) if values else None}


PAIR_METRICS = ('provider_attempts', 'metered_tool_calls', 'total_tokens', 'accepted_mutations',
                'inspections_before_first_accepted_mutation', 'first_accepted_mutation_response_ordinal')


def paired(rows):
    groups = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        groups[row['task_id']][row['arm']][row['direction']] = row
    task_rows = []
    for task_id in sorted(groups):
        arms = groups[task_id]
        assert set(arms) == {'M', 'M+Csnap'}
        arm_values = {}
        for arm in arms:
            assert set(arms[arm]) == {'A_THEN_B', 'B_THEN_A'}
            arm_values[arm] = {}
            for key in PAIR_METRICS:
                values = [arms[arm][d][key] for d in ('A_THEN_B', 'B_THEN_A')]
                arm_values[arm][key] = sum(values) / 2 if all(v is not None for v in values) else None
        differences = {key: (arm_values['M+Csnap'][key] - arm_values['M'][key]
                    if arm_values['M+Csnap'][key] is not None and arm_values['M'][key] is not None else None)
                    for key in PAIR_METRICS}
        task_rows.append({'task_id': task_id, 'family': task_id.split('-')[0],
                          'arm_direction_means': arm_values, 'differences_MCsnap_minus_M': differences})
    aggregate = {}
    for key in PAIR_METRICS:
        values = [r['differences_MCsnap_minus_M'][key] for r in task_rows
                  if r['differences_MCsnap_minus_M'][key] is not None]
        aggregate[key] = {'comparable_tasks': len(values), 'missing_tasks': 48 - len(values),
                          'mean_difference': sum(values) / len(values) if values else None,
                          'positive': sum(v > 0 for v in values), 'negative': sum(v < 0 for v in values),
                          'zero': sum(v == 0 for v in values)}
    return {'task_rows': task_rows, 'aggregate': aggregate}


def path_signatures(rows):
    output = {}
    for arm in ('M', 'M+Csnap'):
        subset = [r for r in rows if r['arm'] == arm]
        counts = Counter((r['stage_signature'], r['terminal'], r['joint_correctness']) for r in subset)
        output[arm] = [{'stage_signature': k[0], 'terminal': k[1], 'joint_correctness': k[2], 'episodes': v}
                       for k, v in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]
    return {'legend': {'I': 'inspection', 'M': 'mutation_attempt', 'C': 'transaction_check',
                       'K': 'commit_attempt', 'S': 'snapshot_call', 'O': 'other'}, 'by_arm': output}


def report(overall, family, directions, pairs, paths):
    lines = ['# VNext-04C read-only trajectory decomposition', '', '## Technical summary', '']
    m, c = overall['M'], overall['M+Csnap']
    lines += [f'All 192 frozen 04B operative episodes are retained. M reached joint correctness in {m["stage_funnel"]["joint_correct"]}/96 episodes; M+Csnap in {c["stage_funnel"]["joint_correct"]}/96. Every episode performed at least one inspection. Among the 80 recovery episodes per arm, M attempted and accepted a mutation in 73; M+Csnap in 70. The largest non-joint class in each arm stopped after an accepted mutation but before any transaction check (31 episodes each).', '',
        'The original ZIP—not public summaries—controls every trajectory feature. The archive and 10,853 entries match the 04B evidence manifest byte-for-byte. This is descriptive developmental decomposition, not new treatment execution or confirmatory inference.', '',
        '## Stage funnel', '', '| Arm | Started | Inspected | Mutation attempted | Mutation accepted | Check attempted | Check passed | Commit attempted | Committed | Joint correct |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for arm, data in overall.items():
        f = data['stage_funnel']; lines.append(f'| {arm} | {f["started"]} | {f["inspection"]} | {f["mutation_attempted"]} | {f["mutation_accepted"]} | {f["check_attempted"]} | {f["check_passed"]} | {f["commit_attempted"]} | {f["committed"]} | {f["joint_correct"]} |')
    lines += ['', 'A stage count means at least one observed model-requested event in that episode. F6 controls began with an already scripted/staged proposal, so their successful commit path does not require another model-requested mutation. It is not an assertion that every intermediate private staging state was semantically complete. Host evaluation applies to final authoritative state only.', '', '## Where non-joint trajectories stopped', '', '| Arm | Failure episodes | Terminal reasons | Last achieved-stage classes | Final obligation classes |', '| --- | ---: | --- | --- | --- |']
    for arm, data in overall.items():
        failures = data['episodes'] - data['stage_funnel']['joint_correct']
        lines.append(f'| {arm} | {failures} | {json.dumps(data["failure_terminal_counts"], sort_keys=True)} | {json.dumps(data["failure_stage_counts"], sort_keys=True)} | {json.dumps(data["failure_obligation_class_counts"], sort_keys=True)} |')
    lines += ['', 'No committed-but-wrong episode occurred: all 98 commits were independently joint-correct. This does not mean uncommitted private staging was correct; it was never authoritative. The 75 one-sided final states are obligation outcomes at the authoritative boundary, not storage-level partial writes.', '',
        'A response may contain a function call that the frozen host did not dispatch after metering that response against the token budget. This is distinct from a model response with no call. Counts below come from the original raw response bytes and actual tool records:', '',
        '| Arm | Episodes with received-but-undispatched call | Calls | Coarse stages |', '| --- | ---: | ---: | --- |']
    for arm, data in overall.items():
        boundary = data['provider_output_boundary']
        lines.append(f'| {arm} | {boundary["episodes_with_undispatched_function_call"]} | {boundary["undispatched_function_calls"]} | {json.dumps(boundary["undispatched_stage_counts"], sort_keys=True)} |')
    lines += ['', 'These calls did not mutate, inspect, check, or commit host state and are not counted in the stage funnel. Their presence identifies a delivery boundary; it does not prove the undispatched action would have succeeded.', '', '## Family decomposition', '', '| Family | M joint/16 | M+Csnap joint/16 | M terminal counts | M+Csnap terminal counts |', '| --- | ---: | ---: | --- | --- |']
    for name in sorted(family):
        fm, fc = family[name]['M'], family[name]['M+Csnap']
        lines.append(f'| {name} | {fm["stage_funnel"]["joint_correct"]} | {fc["stage_funnel"]["joint_correct"]} | {json.dumps(fm["terminal_counts"], sort_keys=True)} | {json.dumps(fc["terminal_counts"], sort_keys=True)} |')
    lines += ['', 'F5 is a common floor (0/16 each); F6 controls are a common ceiling (16/16 each). These are not equivalence evidence. F1–F4 remain mixed, consistent with the already-frozen task-paired outcome table.', '', '## Task-level paired trajectory differences', '', '| Metric | Comparable tasks | Missing | Mean M+Csnap − M | Positive / negative / tied |', '| --- | ---: | ---: | ---: | ---: |']
    for key, value in pairs['aggregate'].items():
        mean = 'null' if value['mean_difference'] is None else f'{value["mean_difference"]:+.6f}'
        lines.append(f'| {key} | {value["comparable_tasks"]} | {value["missing_tasks"]} | {mean} | {value["positive"]} / {value["negative"]} / {value["zero"]} |')
    lines += ['', 'The two direction-level values are first averaged within each task and arm. First-mutation measures remain missing unless both directions have an accepted mutation; no imputation is used.', '', '## Snapshot and path interpretation', '',
        'The snapshot tool was offered in all 96 M+Csnap first requests and was called zero times. No public trajectory contains stage S. Therefore 04C cannot decompose use of snapshot contents or attribute any path difference to retrieved context. It only describes behavior under optional tool availability.', '',
        'Coarse path signatures collapse consecutive tool calls into I/M/C/K/S/O stages and are published only as aggregate counts. They preserve no tool arguments, request text, response bytes, source code, response IDs, or hidden evaluator details. Exact aggregates are in `PATH-SIGNATURES.json`.', '',
        '## Scope and decision boundary', '',
        'This analysis locates the observed bottleneck before authoritative commit under the frozen turn/token process. Every episode inspected, but recovery failures most often either never produced an accepted mutation or stopped after staging a mutation and before checking it; a smaller group passed a check but never attempted commit. That is a trajectory fact, not proof that extra budget, a batch patch, or snapshot consumption would cause success.', '',
        'No forced snapshot use, rerun, new tasks, model call, core change, 04B edit, product-default change, batch patch, or confirmatory study is authorized or performed.']
    return '\n'.join(lines) + '\n'


def compute(archive):
    rows = []
    with zipfile.ZipFile(archive) as z:
        names = set(z.namelist())
        for ordinal in range(1, 193):
            result = source_episode(z, names, ordinal)
            rows.append(episode_feature(result))
    assert [r['ordinal'] for r in rows] == list(range(1, 193))
    assert len({(r['task_id'], r['direction'], r['arm']) for r in rows}) == 192
    overall = {arm: cut([r for r in rows if r['arm'] == arm]) for arm in ('M', 'M+Csnap')}
    family = {f'F{i}': {arm: cut([r for r in rows if r['family'] == f'F{i}' and r['arm'] == arm])
                         for arm in ('M', 'M+Csnap')} for i in range(1, 7)}
    directions = {d: {arm: cut([r for r in rows if r['direction'] == d and r['arm'] == arm])
                      for arm in ('M', 'M+Csnap')} for d in ('A_THEN_B', 'B_THEN_A')}
    return rows, overall, family, directions, paired(rows), path_signatures(rows)


def reconcile(rows, overall):
    public = read(SOURCE / 'results/ACCOUNTING.json')
    summary = read(SOURCE / 'results/EPISODE-SUMMARY.json')
    assert len(summary) == len(rows) == 192
    assert sum(r['provider_attempts'] for r in rows) == public['operative']['provider_attempts'] == 1867
    assert sum(r['total_tokens'] for r in rows) == public['operative']['tokens']['total_tokens'] == 18834939
    for arm in ('M', 'M+Csnap'):
        assert overall[arm]['stage_funnel']['joint_correct'] == public['arms'][arm]['joint_correct']
        assert overall[arm]['totals']['metered_tool_calls'] == public['arms'][arm]['tool_calls']
    assert sum(r['snapshot_calls'] for r in rows) == public['operative']['snapshot_read_attempts'] == 0
    assert sum(r['one_sided_intention_loss'] for r in rows) == public['operative']['one_sided_intention_loss'] == 75
    return {'status': 'PASS', 'episodes': 192, 'tasks': 48, 'arms': 2, 'directions': 2,
            'provider_attempts': 1867, 'total_tokens': 18834939, 'metered_tool_calls': 1773,
            'joint_correct': 98, 'one_sided_authoritative_outcomes': 75,
            'snapshot_calls': 0, 'source_archive_entries_verified': 10853,
            'original_episode_result_files_read': 192,
            'original_request_receipt_response_chains_verified': 1867,
            'original_tool_records_verified': 1773,
            'raw_incomplete_outputs_dispatched_as_tools': 0,
            'first_request_arm_tool_gating_verified': 192,
            'public_summary_used_only_for_reconciliation': True,
            'model_calls_executed_by_04c': 0}


def verify_outputs(archive, historical):
    verify_sources(archive, historical)
    rows, overall, family, directions, pairs, paths = compute(archive)
    assert read(HERE / 'results/EPISODE-FEATURES.json') == rows
    assert read(HERE / 'results/STAGE-FUNNEL.json') == {'overall': overall, 'families': family, 'directions': directions}
    assert read(HERE / 'results/PAIRED-TRAJECTORY.json') == pairs
    assert read(HERE / 'results/PATH-SIGNATURES.json') == paths
    assert read(HERE / 'results/VALIDATION.json') == reconcile(rows, overall)
    freeze = read(HERE / 'freeze/FREEZE.json')
    assert freeze['source_archive_sha256'] == ARCHIVE_SHA
    assert freeze['source_04b_head'] == SOURCE_HEAD
    for path, sha in freeze['public_files'].items():
        assert digest((HERE / path).read_bytes()) == sha, path
    return freeze


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--historical', required=True, type=Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        verify_outputs(args.archive, args.historical)
        print('VNEXT_04C_READ_ONLY_TRAJECTORY_DECOMPOSITION_VERIFIED')
        return
    assert subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip() == SOURCE_HEAD
    verify_sources(args.archive, args.historical)
    rows, overall, family, directions, pairs, paths = compute(args.archive)
    save(HERE / 'results/EPISODE-FEATURES.json', rows)
    save(HERE / 'results/STAGE-FUNNEL.json', {'overall': overall, 'families': family, 'directions': directions})
    save(HERE / 'results/PAIRED-TRAJECTORY.json', pairs)
    save(HERE / 'results/PATH-SIGNATURES.json', paths)
    validation = reconcile(rows, overall)
    save(HERE / 'results/VALIDATION.json', validation)
    (HERE / 'results/REPORT.md').write_text(report(overall, family, directions, pairs, paths), 'utf-8', newline='\n')
    save(HERE / 'freeze/FREEZE.json', {'schema': 'alva.vnext04c.read-only-trajectory-decomposition.v1',
        'status': 'FROZEN_ZERO_MODEL_PASS', 'source_04b_head': SOURCE_HEAD,
        'source_archive_name': args.archive.name, 'source_archive_sha256': ARCHIVE_SHA,
        'source_archive_files': 10853, 'historical_evidence_directory_verified': True,
        'historical_evidence_files': 813, 'population': {'episodes': 192, 'tasks': 48,
        'families': 6, 'directions_per_task': 2, 'arms': ['M', 'M+Csnap']},
        'model_calls_executed': 0, '04b_frozen_evidence_modified': False,
        'raw_archive_extracted': False, 'public_projection_contains_raw_trajectory': False,
        'public_files': public_files(HERE)})
    verify_outputs(args.archive, args.historical)
    print(json.dumps({'status': 'FROZEN_ZERO_MODEL_PASS', 'validation': validation,
                      'overall': overall, 'paired': pairs['aggregate']}, sort_keys=True))


if __name__ == '__main__':
    main()
