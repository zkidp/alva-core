"""Read-only evidence audit, then additive aggregate/paired evidence seal.

Never imports a credential or sends a provider request. Frozen evaluator remains
host-side. All public exports are explicit aggregates, IDs, hashes and statuses.
"""
import argparse
import copy
import json
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path
import run_responses as run
from adapter import continuation, usage_of
from harness import digest, encoded, files, read, save, graph, authority
from analysis.evaluator import evaluate
from freeze_amendment import verify, SNAPSHOT

PRICE = {'as_of': '2026-09-08', 'currency': 'USD', 'per_million': {
    'uncached_input': 0.20, 'cache_read': 0.02, 'cache_write': 0.25, 'output': 1.20},
    'source': 'https://developers.openai.com/api/docs/models/gpt-5.6-luna',
    'type': 'LIST_PRICE_ESTIMATE_NOT_PROVIDER_INVOICE', 'cache_write_multiplier': 1.25}


def estimated_cost(usage):
    if usage is None:
        return None
    details = usage['raw'].get('input_tokens_details', {})
    cached, written = (details.get(k) for k in ('cached_tokens', 'cache_write_tokens'))
    if any(type(v) is not int or v < 0 for v in (cached, written)):
        return None
    plain = usage['input_tokens'] - cached - written
    if plain < 0:
        return None
    assert usage['input_tokens'] <= 120000  # no long-context surcharge tier reached
    return (plain * .20 + cached * .02 + written * .25 + usage['output_tokens'] * 1.20) / 1000000


def audit_episode(folder, wire, binding, task=None, binary=None):
    result = read(folder / 'result.json')
    assert result['identity']['ordinal'] == binding['ordinal']
    assert all(binding[k] == v for k, v in result['identity'].items())
    assert result['first_request_binding'] == binding
    assert result['operative'] is True and result['evidence_wave'] == 'RESPONSES_TRANSPORT_AMENDMENT_01'
    assert not any(r['request']['tool'] in {'begin_recovery', 'register_recovery_intent', 'inspect_recovery_context'}
                   for r in result['native_history'])
    first_bytes = (wire / binding['wire_path']).read_bytes()
    first = json.loads(first_bytes)
    history = copy.deepcopy(first['input'])
    totals = dict(total_tokens=0, input_tokens=0, output_tokens=0)
    tool_count = 0
    receipt_paths = sorted((folder / 'attempts').glob('*.receipt.json'))
    started_paths = sorted((folder / 'attempts').glob('*.started.json'))
    assert len(started_paths) == len(receipt_paths) == len(result['attempts']) <= 32
    assert len(list((folder / 'tools').glob('*.json'))) == len(result['tools'])
    response_ids, costs = [], []
    for n, (receipt_path, expected) in enumerate(zip(receipt_paths, result['attempts']), 1):
        receipt = read(receipt_path)
        assert receipt == expected and receipt['ordinal'] == n
        assert receipt['automatic_retries'] == 0
        prefix = folder / 'attempts' / f'{n:03d}'
        body = prefix.with_suffix('.request.json').read_bytes()
        request = json.loads(body)
        assert digest(body) == receipt['request_sha256'] == read(prefix.with_suffix('.started.json'))['request_sha256']
        assert body == (first_bytes if n == 1 else encoded(continuation(first, history, totals)))
        assert request['reasoning'] == {'effort': 'high'} and request['parallel_tool_calls'] is False
        assert request['store'] is request['background'] is request['stream'] is False
        assert request['truncation'] == 'disabled'
        assert totals['total_tokens'] < 120000 and totals['output_tokens'] < 32768 and tool_count < 128
        raw_path = prefix.with_suffix('.response.raw')
        response = {}
        if receipt['response_sha256'] is not None:
            raw = raw_path.read_bytes()
            assert digest(raw) == receipt['response_sha256']
            try:
                response = json.loads(raw)
                if not isinstance(response, dict): response = {}
            except (ValueError, UnicodeError):
                response = {}
        else:
            assert not raw_path.exists()
        usage = usage_of(response)
        assert usage == receipt['usage']
        costs.append(estimated_cost(usage))
        if usage:
            for key in totals:
                totals[key] += usage[key]
        if receipt['response_id']:
            response_ids.append(receipt['response_id'])
        if receipt['http_status'] == 200 and usage and response.get('model') == 'gpt-5.6-luna' and response.get('id') and isinstance(response.get('output'), list):
            history.extend(copy.deepcopy(response['output']))
        calls = {item['call_id']: item for item in response.get('output', [])
                 if isinstance(item, dict) and item.get('type') == 'function_call' and 'call_id' in item}
        for tool_index, tool in enumerate(result['tools'], 1):
            if tool['response_ordinal'] != n:
                continue
            assert totals['total_tokens'] < 120000 and totals['output_tokens'] < 32768 and tool_count < 128
            assert read(folder / 'tools' / f'{tool_index:03d}.json') == tool
            call = calls[tool['tool_call_id']]
            assert call['name'] == tool['name']
            history.append({'type': 'function_call_output', 'call_id': tool['tool_call_id'],
                            'output': encoded(tool['transport_result']).decode('utf-8')})
            tool_count += tool['metered_tool_calls']
    assert history == result['input_history']
    assert result['usage']['provider_requests'] == len(receipt_paths)
    assert result['usage']['tool_calls'] == tool_count <= 128
    complete = all(a['usage'] is not None for a in result['attempts'])
    assert result['usage_complete'] == complete
    for key in ('total_tokens', 'output_tokens'):
        assert result['known_usage_subtotal'][key] == totals[key]
        assert result['usage'][key] == (totals[key] if complete else None)
    assert result['final_authority'] == authority(folder / 'workspace')
    if task is not None:
        recheck = evaluate(binary, folder / 'workspace', graph(binary, folder / 'workspace'), task['final_evaluator'])
        assert recheck == result['evaluator']
    e = result['evaluator']
    obligations = [o['passed'] for o in e['obligations']]
    assert len(obligations) == 2 and all(type(v) is bool for v in obligations)
    assert e['joint_correctness'] == (all(obligations) and e['compiler']['exit_code'] == 0)
    assert e['one_sided_intention_loss'] == (obligations[0] != obligations[1])
    assert e['storage_level_partial_write'] == 'NOT_INFERRED_FROM_INTENTIONS'
    expected_verification = ('PASSED' if e['joint_correctness'] else 'FAILED') if result['committed'] else 'UNKNOWN'
    assert result['verification'] == expected_verification
    snapshots = [(i, t) for i, t in enumerate(result['tools']) if t['name'] == SNAPSHOT]
    successful_reads = [i for i, t in snapshots if t['result'].get('ok') is True]
    events = [t['result'].get('execution', {}).get('state') for t in result['tools']]
    accepted = [i for i, state in enumerate(events) if state == 'mutation_staged']
    attempted = [i for i, t in enumerate(result['tools']) if t['name'] in
        {'create_literal', 'create_reference', 'create_call', 'create_binary', 'create_if',
         'replace_expression', 'change_field', 'rename_entity', 'add_param', 'add_call_arg'}]
    if binding['arm'] == 'M': assert not successful_reads
    if binding['control']: assert not successful_reads
    stale = sum(r['response'].get('error_code') == 'E_AEP_CONFLICT' for t in result['tools'] for r in t['native_records'])
    setup_operations = len(result['native_history']) - sum(len(t['native_records']) for t in result['tools'])
    row = {**result['identity'], 'family': binding['task_id'].split('-')[0],
        'terminal': result['terminal'], 'joint_correctness': e['joint_correctness'],
        'compiler_project_check_passed': e['compiler']['exit_code'] == 0,
        'structural_checks_passed': all(c['ok'] for o in e['obligations'] for c in o['checks'] if c['check'] != 'behavior'),
        'behavioral_checks_passed': all(c['ok'] for o in e['obligations'] for c in o['checks'] if c['check'] == 'behavior'),
        'obligations_passed': obligations, 'one_sided_intention_loss': e['one_sided_intention_loss'],
        'storage_level_partial_write': 'NOT_MEASURED', 'committed': result['committed'],
        'verification': result['verification'], 'provider_attempts': len(receipt_paths),
        'tool_calls': tool_count, 'model_tool_invocations': len(result['tools']),
        'native_setup_operations_outside_budget': setup_operations,
        'usage_complete': complete, 'input_tokens': totals['input_tokens'] if complete else None,
        'output_tokens': totals['output_tokens'] if complete else None,
        'total_tokens': totals['total_tokens'] if complete else None,
        'known_token_subtotals': totals, 'unknown_usage_attempts': sum(a['usage'] is None for a in result['attempts']),
        'estimated_list_price_usd': sum(costs) if all(c is not None for c in costs) else None,
        'known_estimated_cost_subtotal_usd': sum(c for c in costs if c is not None),
        'snapshot_read_attempts': len(snapshots), 'successful_snapshot_reads': len(successful_reads),
        'successful_read_no_later_accepted_mutation_proxy': bool(successful_reads) and not any(i > successful_reads[0] for i in accepted),
        'cognitive_snapshot_use': 'NOT_IDENTIFIABLE',
        'first_attempted_mutation_response_ordinal': result['tools'][attempted[0]]['response_ordinal'] if attempted else None,
        'first_accepted_mutation_response_ordinal': result['tools'][accepted[0]]['response_ordinal'] if accepted else None,
        'accepted_mutations': len(accepted), 'execution_states': dict(Counter(s for s in events if s)),
        'tool_schema_argument_failures': sum(t['invalid_arguments'] is not None for t in result['tools']),
        'tool_error_codes': dict(Counter(t['result'].get('error_code', 'UNKNOWN') for t in result['tools'] if not t['result'].get('ok'))),
        'initial_recovery_cycles': int(not binding['control']), 'execution_stale_rejections': stale,
        'additional_recovery_cycles': sum(e['event'] == 'recovery_started' for e in result['host_recovery_events']),
        'wall_seconds': result['wall_seconds'], 'result_sha256': digest((folder / 'result.json').read_bytes())}
    row['budget_limits_reached'] = [key for key, value in (
        ('provider_attempts', len(receipt_paths) >= 32), ('tool_calls', tool_count >= 128),
        ('total_tokens', totals['total_tokens'] >= 120000), ('output_tokens', totals['output_tokens'] >= 32768),
        ('wall_seconds', result['wall_seconds'] >= 900)) if value]
    row['total_tokens_above_120k'] = max(0, totals['total_tokens'] - 120000) if complete else None
    row['provider_incomplete_reason'] = (response.get('incomplete_details') or {}).get('reason')
    return row, response_ids


def paired(rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(row['task_id'], {}).setdefault(row['arm'], {})[row['direction']] = row['joint_correctness']
    table = []
    for task, arms in sorted(grouped.items()):
        assert set(arms) == {'M', 'M+Csnap'}
        assert all(set(a) == {'A_THEN_B', 'B_THEN_A'} for a in arms.values())
        m, c = (sum(arms[arm].values()) / 2 for arm in ('M', 'M+Csnap'))
        table.append({'task_id': task, 'family': task.split('-')[0], 'direction_outcomes': arms,
                      'score_M': m, 'score_MCsnap': c, 'D': c - m})
    return table


def summary(table):
    def cut(subset):
        return {'tasks': len(subset), 'mean_M': sum(t['score_M'] for t in subset) / len(subset),
                'mean_MCsnap': sum(t['score_MCsnap'] for t in subset) / len(subset),
                'paired_mean_D': sum(t['D'] for t in subset) / len(subset),
                'positive_pairs': sum(t['D'] > 0 for t in subset),
                'negative_pairs': sum(t['D'] < 0 for t in subset),
                'zero_pairs': sum(t['D'] == 0 for t in subset)}
    return {'overall': cut(table),
            'families': {f'F{i}': cut([t for t in table if t['family'] == f'F{i}']) for i in range(1, 7)},
            'recovery_only_F1_F5': cut([t for t in table if t['family'] != 'F6']),
            'controls_F6': cut([t for t in table if t['family'] == 'F6'])}


def accounting(rows):
    def group(part):
        complete = all(r['usage_complete'] for r in part)
        cost_complete = all(r['estimated_list_price_usd'] is not None for r in part)
        return {'episodes': len(part), 'joint_correct': sum(r['joint_correctness'] for r in part),
            'committed': sum(r['committed'] for r in part),
            'provider_attempts': sum(r['provider_attempts'] for r in part),
            'tool_calls': sum(r['tool_calls'] for r in part),
            'terminal_counts': dict(Counter(r['terminal'] for r in part)),
            'tokens': {k: sum(r[k] for r in part) if complete else None for k in ('input_tokens', 'output_tokens', 'total_tokens')},
            'known_token_subtotals': {k: sum(r['known_token_subtotals'][k] for r in part) for k in ('input_tokens', 'output_tokens', 'total_tokens')},
            'unknown_usage_attempts': sum(r['unknown_usage_attempts'] for r in part),
            'estimated_list_price_usd': sum(r['estimated_list_price_usd'] for r in part) if cost_complete else None,
            'known_estimated_cost_subtotal_usd': sum(r['known_estimated_cost_subtotal_usd'] for r in part),
            'one_sided_intention_loss': sum(r['one_sided_intention_loss'] for r in part),
            'compiler_project_check_passed': sum(r['compiler_project_check_passed'] for r in part),
            'committed_compiler_invalid': sum(r['committed'] and not r['compiler_project_check_passed'] for r in part),
            'storage_partial_writes': 'NOT_MEASURED',
            'snapshot_read_attempts': sum(r['snapshot_read_attempts'] for r in part),
            'episodes_attempting_snapshot': sum(r['snapshot_read_attempts'] > 0 for r in part),
            'episodes_successfully_reading_snapshot': sum(r['successful_snapshot_reads'] > 0 for r in part),
            'initial_recovery_cycles': sum(r['initial_recovery_cycles'] for r in part),
            'additional_recovery_cycles': sum(r['additional_recovery_cycles'] for r in part),
            'execution_stale_rejections': sum(r['execution_stale_rejections'] for r in part)}
    operative = group(rows)
    operative['budget_delivery'] = {
        'policy': 'Frozen pre-request cumulative eligibility plus exact min(8192, remaining output, remaining total) output cap; no input-token reservation.',
        'episodes_observed_above_120k': sum(r['total_tokens_above_120k'] is not None and r['total_tokens_above_120k'] > 0 for r in rows),
        'known_tokens_above_120k_sum': sum(r['total_tokens_above_120k'] or 0 for r in rows),
        'maximum_observed_episode_total_tokens': max(r['total_tokens'] for r in rows if r['total_tokens'] is not None),
        'claim_all_actual_episode_usage_at_most_120k': False,
        'no_model_requested_tool_dispatched_after_usage_reaches_token_threshold': True,
        'analysis_does_not_reclassify_or_rerun_episodes': True}
    eligible = [r for r in rows if r['arm'] == 'M+Csnap' and not r['control']]
    return {'operative': operative,
        'arms': {a: group([r for r in rows if r['arm'] == a]) for a in ('M', 'M+Csnap')},
        'families_by_arm': {f'F{i}': {a: group([r for r in rows if r['family'] == f'F{i}' and r['arm'] == a])
                            for a in ('M', 'M+Csnap')} for i in range(1, 7)},
        'snapshot_adoption': {'denominator_eligible_episodes': len(eligible),
            'numerator_successful_read_episodes': sum(r['successful_snapshot_reads'] > 0 for r in eligible),
            'rate': sum(r['successful_snapshot_reads'] > 0 for r in eligible) / len(eligible)},
        'M_Csnap_controls': group([r for r in rows if r['arm'] == 'M+Csnap' and r['control']]),
        'actual_project': {'historical_nonoperative_attempts': 73,
            'corrected_operative_attempts': operative['provider_attempts'],
            'total_attempts': 73 + operative['provider_attempts'],
            'historical_unknown_processing_billing_attempts': 1,
            'total_provider_tokens': None, 'total_provider_cost_usd': None,
            'usage_cost_status': 'PARTIALLY_UNKNOWN_HISTORICAL_USAGE_NOT_ZERO'}, 'pricing': PRICE}


def snapshot_availability(private):
    rows = []
    for case in read(run.FROZEN / 'freeze/BOUNDARY-SNAPSHOT-MANIFEST.json')['cases']:
        row = {k: case[k] for k in ('case_id', 'task_id', 'family', 'control', 'snapshot_sha256')}
        if not case['control']:
            context = read(private / 'cases' / case['case_id'] / 'snapshot.json')['native_response']['result']
            row.update(current_target_available=context['current_target'] is not None,
                target_rebinding=context['target_rebinding'],
                signature_change_facts_available=any(t['change'] == 'signature_changed' for t in context['concurrent_change_summary']['changed_targets']),
                delta_truncated=context['concurrent_change_summary']['changed_targets_truncated'])
        else:
            row.update(current_target_available=None, target_rebinding='NO_STALE_BOUNDARY_SNAPSHOT',
                       signature_change_facts_available=None, delta_truncated=None)
        rows.append(row)
    return {'cases': rows, 'available_snapshots': sum(not r['control'] for r in rows),
            'current_target_available': sum(r['current_target_available'] is True for r in rows),
            'rebinding_categories': dict(Counter(r['target_rebinding'] for r in rows)),
            'snapshots_with_signature_change_facts': sum(r['signature_change_facts_available'] is True for r in rows)}


def report_text(comparisons, ledger):
    overall = comparisons['overall']
    sections = [('Overall', overall), *comparisons['families'].items(),
                ('F1-F5 recovery only', comparisons['recovery_only_F1_F5']),
                ('F6 controls', comparisons['controls_F6'])]
    body = ('# 04B corrected Responses execution\n\n## Technical summary\n\n'
        f'All 192 operative episodes terminated. Mean task score: M {overall["mean_M"]:.6f}, '
        f'M+Csnap {overall["mean_MCsnap"]:.6f}; paired mean difference '
        f'{overall["paired_mean_D"]:+.6f} ({100 * overall["paired_mean_D"]:+.3f} percentage points). '
        'This is fresh independent developmental validation, not confirmatory evidence.\n\n'
        'Source: [paired summary](PAIRED-SUMMARY.json) and [all 48 paired tasks](TASK-PAIRED-TABLE.md).\n\n'
        '## Scope and measurement\n\n'
        '48 frozen tasks, eight each in F1-F6; two directions and two arms per task. '
        'Per-arm task score is the mean of the two direction-level binary outcomes; '
        'D = M+Csnap minus M. Directions are repeated observations, not independent tasks. '
        'All scheduled outcomes, including budget/tool/provider failures, remain included. '
        'Joint correctness is the unchanged host-side authoritative-state evaluator, '
        'not commit success or model self-report.\n\n'
        'Both arms use the unchanged 04A minimal recovery loop. M+Csnap adds only '
        'optional historical snapshot access. The 160 recovery continuations and '
        '32 serial controls start from scripted zero-model native proposals. '
        'This does not measure initial agent planning, generic merging, full 02B '
        'lifecycle, or long-session forgetting.\n\n'
        '## Complete paired comparison\n\n'
        '| Scope | Tasks | M mean | M+Csnap mean | Paired D | Positive / negative / tied tasks |\n'
        '| --- | ---: | ---: | ---: | ---: | ---: |\n')
    for name, cut in sections:
        body += (f'| {name} | {cut["tasks"]} | {cut["mean_M"]:.6f} | {cut["mean_MCsnap"]:.6f} | '
                 f'{cut["paired_mean_D"]:+.6f} | {cut["positive_pairs"]} / {cut["negative_pairs"]} / {cut["zero_pairs"]} |\n')
    body += ('\nThese are descriptive paired results over the complete frozen population. '
        'The family rows retain eight tasks each; recovery-only and control rows '
        'answer different questions. No p-value, SESOI, equivalence claim or '
        'post-hoc task filter is introduced.\n\n## Requests, tokens and estimated cost\n\n'
        '| Arm | Joint-correct episodes | Attempts | Tool calls | Total tokens | Estimated USD |\n'
        '| --- | ---: | ---: | ---: | ---: | ---: |\n')
    for arm, cut in ledger['arms'].items():
        cost = cut['estimated_list_price_usd']
        body += (f'| {arm} | {cut["joint_correct"]} / {cut["episodes"]} | {cut["provider_attempts"]} | '
                 f'{cut["tool_calls"]} | {cut["tokens"]["total_tokens"]} | '
                 f'{format(cost, ".6f") if cost is not None else "UNKNOWN"} |\n')
    adoption = ledger['snapshot_adoption']
    body += (f'\nSnapshot adoption: {adoption["numerator_successful_read_episodes"]} / '
        f'{adoption["denominator_eligible_episodes"]} eligible M+Csnap recovery episodes '
        f'({100 * adoption["rate"]:.2f}%). Controls and failed read attempts are separate in '
        '[accounting](ACCOUNTING.json). A read does not identify cognitive use. '
        'The no-later-accepted-mutation proxy remains explicitly a proxy in '
        '[episode summaries](EPISODE-SUMMARY.json). No adoption-conditioned treatment effect is estimated.\n\n'
        'Cost is a list-price estimate, not an invoice: $0.20/M ordinary input, '
        '$0.02/M cache-read, $0.25/M cache-write, $1.20/M output, using actual '
        'reported cache categories. Missing usage/cache fields produce UNKNOWN, not zero. '
        '[OpenAI Luna pricing, checked September 8, 2026](https://developers.openai.com/api/docs/models/gpt-5.6-luna). '
        'These totals describe the delivered workflow; they do not isolate snapshot text '
        'length from extra turns, tool use or other behavior.\n\n'
        'Budget caveat: the frozen rule tests cumulative usage before a request and '
        'caps its output at min(8192, remaining output, remaining total). It does not '
        'reserve the next input tokens. Therefore the last request can take actual '
        'episode usage above 120k; this is not a claim that every billed episode '
        'remained below 120k. No usage is truncated, no budget algorithm is changed '
        'mid-wave and no affected episode is excluded. '
        f'{ledger["operative"]["budget_delivery"]["episodes_observed_above_120k"]} episodes exceeded '
        f'120k, with {ledger["operative"]["budget_delivery"]["known_tokens_above_120k_sum"]} '
        'known tokens above that threshold in total. See the per-episode overrun fields.\n\n'
        '## Historical and operative accounting stay separate\n\n'
        f'The operative wave contains {ledger["operative"]["provider_attempts"]} provider attempts. '
        f'Actual project attempts total {ledger["actual_project"]["total_attempts"]}, including '
        '73 retained historical incident attempts (72 HTTP 400, one unknown processing/billing). '
        'Historical usage and actual project cost remain partially unknown. '
        'The explicit Incident-01-to-Amendment-01 resolver supersedes the incompatible '
        'wire contract, not unfavorable observed outcomes. It is not latest-wins.\n\n'
        '## Validation and interpretation limits\n\n'
        'All actual first requests match the frozen wire hashes. Every continuation '
        'was reconstructed from full prior response output and actual tool results; '
        'receipts, usage, IDs and final authoritative evaluations were checked. '
        'Original inputs, historical evidence, core, binary and helper remain unchanged. '
        'Private raw evidence is archived with a per-file hash manifest; public exports '
        'contain summaries/hashes rather than task text, hidden oracles or credentials.\n\n'
        'One-sided intention loss is reported separately. Storage-level partial writes '
        'are NOT MEASURED by XOR of obligation outcomes. Compiler, structural and '
        'behavioral checks are the existing bounded checks, not a proof for arbitrary programs.\n\n'
        'Stop here for developmental interpretation. No default-product rollout, '
        'new benchmark, batch patch or large confirmatory study is started. '
        'Neither ties nor a ceiling establish equivalence; any product decision must '
        'consider the full paired pattern and cost within these scope limits.\n')
    return body


def main():
    parser = argparse.ArgumentParser()
    for name in ('core', 'private', 'wire', 'evidence'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--seal', action='store_true')
    args = parser.parse_args()
    amendment = verify(args.core, args.private, args.wire)
    historical_manifest = read(run.HERE.parent / 'vnext-04b-provider-execution/results/EVIDENCE-MANIFEST.json')
    historical_root = args.evidence.parent / 'vnext-04b-execution'
    assert files(historical_root) == historical_manifest['files']
    historical_validation = read(run.HERE.parent / 'vnext-04b-provider-execution/results/INCIDENT-VALIDATION.json')
    assert digest((args.evidence.parent / historical_validation['archive_name']).read_bytes()) == historical_validation['archive_sha256']
    rows, ids = [], []
    tasks = {t['task_id']: t for t in read(args.private / 'inputs/universe.json')}
    for binding in amendment['bindings']:
        folder = args.evidence / 'episodes' / f'{binding["ordinal"]:03d}'
        if not (folder / 'result.json').exists():
            continue
        row, response_ids = audit_episode(folder, args.wire, binding,
            tasks[binding['task_id']], args.core / 'alva/target/release/alva.exe')
        rows.append(row)
        ids.extend(response_ids)
    assert len(ids) == len(set(ids)), 'duplicate provider response ID'
    if not args.seal:
        print(json.dumps({'audited_terminated_episodes': len(rows), 'unique_provider_response_ids': len(ids),
                          'status': 'READ_ONLY_AUDIT_PASS', 'model_requests_sent_by_analysis': 0}))
        return
    assert len(rows) == 192 and read(args.evidence / 'EXECUTION-COMPLETE.json')['episodes'] == 192
    assert [r['ordinal'] for r in rows] == list(range(1, 193))
    table = paired(rows)
    assert len(table) == 48
    comparisons, ledger = summary(table), accounting(rows)
    dest = run.HERE / 'results'
    save(dest / 'EPISODE-SUMMARY.json', rows)
    save(dest / 'TASK-PAIRED-TABLE.json', table)
    save(dest / 'PAIRED-SUMMARY.json', comparisons)
    save(dest / 'ACCOUNTING.json', ledger)
    save(dest / 'SNAPSHOT-AVAILABILITY.json', snapshot_availability(args.private))
    private_files = files(args.evidence)
    archive = args.evidence.parent / 'VNEXT-04B-RESPONSES-EXECUTION.zip'
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(private_files):
            z.write(args.evidence / path, path)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert {n: digest(z.read(n)) for n in z.namelist()} == private_files
    save(dest / 'EVIDENCE-MANIFEST.json', {'private_files': private_files,
         'file_count': len(private_files), 'content_sha256': digest(encoded(private_files)),
         'archive_name': archive.name, 'archive_sha256': digest(archive.read_bytes()),
         'archive_bytes': archive.stat().st_size})
    save(dest / 'EXECUTION-VALIDATION.json', {'status': 'PASS_TRANSPORT_AND_EVIDENCE_WITH_DISCLOSED_INHERITED_BUDGET_OVERRUN', 'episodes': 192, 'paired_tasks': 48,
         'requests_and_full_histories_reconstructed': True, 'receipt_usage_recomputed': True,
         'all_final_authoritative_evaluations_rechecked': True, 'private_archive_verified': True,
         'original_frozen_files_core_binary_helper_unchanged': True, 'model_requests_sent_by_analysis': 0,
         'historical_resolver_applied': 'INCIDENT-01_TO_RESPONSES-TRANSPORT-AMENDMENT-01',
         'historical_813_files_and_archive_unchanged': True,
         'budget_delivery': ledger['operative']['budget_delivery'],
         'unknown_usage_not_imputed': True, 'no_confirmatory_inference': True})
    run.old.exclusive(dest / 'TASK-PAIRED-TABLE.md', (
        '# 04B task-paired outcomes\n\nEach score averages the two frozen directions; D = M+Csnap minus M.\n\n'
        '| Task | M | M+Csnap | D |\n| --- | ---: | ---: | ---: |\n' +
        ''.join(f'| {t["task_id"]} | {t["score_M"]:.1f} | {t["score_MCsnap"]:.1f} | {t["D"]:+.1f} |\n' for t in table)).encode())
    run.old.exclusive(dest / 'REPORT.md', report_text(comparisons, ledger).encode('utf-8'))
    run.old.exclusive(dest / 'ANALYSIS-QA.md', (
        '# Execution evidence QA\n\n'
        'Assessment: ready to share as fresh independent developmental evidence. '
        'The validate-data workflow guided source reconciliation, denominators, null handling '
        'and separation of inference from descriptive results. User-selected delivery is '
        'the canonical Git evidence package (JSON/Markdown), not an additional app/dashboard.\n\n'
        'Reconciled all 192 unique slots, 48 complete task pairs, both directions, six '
        'eight-task families; no outcome-based exclusions. Rebuilt every wire request '
        'from frozen input/full Responses output/tool results; checked receipt hashes, '
        'usage sums, unique response IDs, tool metering and per-request caps. The '
        'inherited pre-request/output-cap rule is not an all-in billing hard cap: '
        'last-request input can exceed 120k cumulative tokens. Actual overrun is '
        'disclosed without truncation, exclusion or a mid-wave policy change. Re-evaluated '
        'all final authoritative states. No extra model requests were sent by analysis.\n\n'
        'Both arms retain the original tool/runtime dispatch; no begin_recovery, '
        'obligation registration or live inspector was invoked during execution. '
        'Original 8,530 frozen private files, original public bytes, historical 813 '
        'incident files/archive, pinned core/binary/helper all verified unchanged.\n\n'
        'Scientific ledger uses only this operative wave. Historical attempts remain '
        'non-operative under the explicit resolver; unknown usage/billing is not zero. '
        'List-price cost includes the documented cache-write surcharge and is not an invoice.\n\n'
        'Snapshot adoption denominator is 80 eligible M+Csnap recovery episodes, '
        'not only successful tasks/readers. F6 controls have no snapshot. Cognitive '
        'use is not identifiable; no-later-mutation is only a behavioral proxy. '
        'XOR intention loss is not evidence of storage partial writes. No p-values, '
        'new thresholds, equivalence conclusions or changed product defaults.\n\n'
        'Exact tables are used for reproducible lookup; no chart or polished report '
        'platform is needed for the requested evidence freeze. Raw/reference/evaluator '
        'content stays private. The public projection is an explicit field allowlist.\n').encode('utf-8'))
    save(dest / 'EXECUTION-FREEZE.json', {'status': 'COMPLETE_DEVELOPMENTAL_EXECUTION',
        'execution_start': read(args.evidence / 'EXECUTION-START.json'),
        'analysis_sha256': digest(Path(__file__).read_bytes()),
        'result_files': files(dest), 'core_commit': amendment['core_commit'],
        'binary_sha256': amendment['binary_sha256'], 'operative_episodes': 192,
        'operative_provider_attempts': ledger['operative']['provider_attempts'],
        'historical_nonoperative_attempts_retained': 73, 'large_confirmatory_study': 'NOT_AUTHORIZED',
        'batch_patch': 'DEFERRED'})
    print(json.dumps({'status': 'SEALED', 'paired': comparisons, 'accounting': ledger}))


if __name__ == '__main__':
    main()
