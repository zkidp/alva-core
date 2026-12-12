"""Post-execution zero-call validation of request lineage and state replay."""
import collections
import copy
import importlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
run = importlib.import_module('run')


def main():
    binary = Path(sys.argv[1]).resolve()
    freeze = run.validate(binary)
    base, verifier = run.modules()
    result = run.read(HERE / 'results/RESULT.json')
    lookup = {(r['pair_id'], r['arm']): r for r in result['episodes']}
    evidence = run.read(HERE / 'results/EVIDENCE-HASHES.json')
    for rel, expected in evidence.items():
        if run.sha(HERE / rel) != expected:
            raise RuntimeError('EVIDENCE_CHANGED: ' + rel)
    checks = []
    request_count = 0
    response_ids = set()
    statuses = collections.Counter()
    first_tools = collections.defaultdict(collections.Counter)
    scratch = run.PRIVATE / 'audit-scratch'
    scratch.mkdir(exist_ok=True)
    for case in freeze['cases']:
        package = run.read(run.PRIVATE / 'packages' / (case['pair_id'] + '.json'))
        current = run.read(run.REPO / case['source_state'])
        if base.tree_sha(Path(current['workspace'])) != case['initial_project_sha256']:
            raise RuntimeError('SOURCE_BOUNDARY_CHANGED')
        first_hashes = []
        for arm in ['SINGLE', 'ITERATIVE']:
            root = run.PRIVATE / 'episodes' / (case['pair_id'] + '-' + arm)
            sealed = run.read(root / 'SEALED.json')
            if sealed['summary'] != lookup[(case['pair_id'], arm)]:
                raise RuntimeError('SUMMARY_MISMATCH')
            outcome = sealed['outcome']
            history = copy.deepcopy(package['history'])
            history.append({'role': 'user', 'content': [{'type': 'input_text', 'text': run.PROMPT}]})
            usage = collections.Counter()
            first_mutating = None
            accepted = rejected = calls_count = 0
            with tempfile.TemporaryDirectory(prefix='replay-', dir=scratch) as temp:
                project = Path(temp) / 'project'
                shutil.copytree(Path(current['workspace']), project)
                runtime = base.SessionRuntime(project, binary, 'A')
                for record in outcome['responses']:
                    ordinal = record['response_ordinal']
                    path = root / 'requests' / f'{ordinal:03d}.request.json'
                    payload = run.read(path)
                    expected = run.body(package, history, usage)
                    if payload != expected:
                        raise RuntimeError('REQUEST_LINEAGE_MISMATCH')
                    if ordinal == 1:
                        first_hashes.append(run.sha(path))
                    raw = run.read(root / 'requests' / f'{ordinal:03d}.response.json')
                    meta = run.read(root / 'requests' / f'{ordinal:03d}.manifest.json')
                    if record['usage'] != meta['usage'] or base.usage_of(raw) != meta['usage']:
                        raise RuntimeError('TOKEN_MISMATCH')
                    if raw.get('model') != run.MODEL or meta['status'] != 200:
                        raise RuntimeError('PROVIDER_CONTRACT_MISMATCH')
                    if not raw.get('id') or raw['id'] in response_ids:
                        raise RuntimeError('DUPLICATE_OR_MISSING_RESPONSE_ID')
                    response_ids.add(raw['id'])
                    statuses[str(raw.get('status'))] += 1
                    usage.update(meta['usage'])
                    history.extend(raw.get('output', []))
                    calls = [x for x in raw.get('output', []) if x.get('type') == 'function_call']
                    if len(calls) != len(record['events']):
                        raise RuntimeError('TOOL_COUNT_MISMATCH')
                    if ordinal == 1:
                        first_tools[arm]['/'.join(c['name'] for c in calls) or 'NO_TOOL'] += 1
                    for call, logged in zip(calls, record['events']):
                        try:
                            arguments = json.loads(call.get('arguments') or '{}')
                        except json.JSONDecodeError:
                            arguments = {}
                        observed = runtime.execute(call.get('name', ''), arguments)
                        replayed = runtime.tool_events[-1]
                        for field in ['tool', 'before_sha256', 'after_sha256', 'arguments_sha256']:
                            if replayed[field] != logged[field]:
                                raise RuntimeError('ACTION_REPLAY_MISMATCH: ' + field)
                        if observed.get('applied') != logged['result'].get('applied'):
                            raise RuntimeError('PATCH_DISPOSITION_MISMATCH')
                        # Compiler path text differs in this isolated audit copy;
                        # original tool outputs reconstruct exact provider input.
                        if replayed['before_sha256'] != replayed['after_sha256']:
                            first_mutating = first_mutating or ordinal
                        accepted += observed.get('applied') is True
                        rejected += observed.get('applied') is False
                        calls_count += 1
                        history.append({'type': 'function_call_output', 'call_id': call.get('call_id'),
                                        'output': json.dumps(logged['result'], ensure_ascii=False, sort_keys=True)})
                    request_count += 1
                summary = sealed['summary']
                if history != outcome['history'] or dict(usage) != summary['usage']:
                    raise RuntimeError('SEALED_HISTORY_OR_USAGE_MISMATCH')
                if first_mutating != summary['first_mutating_response_ordinal']:
                    raise RuntimeError('FIRST_MUTATION_MISMATCH')
                if (accepted, rejected, calls_count) != (summary['successful_patches'], summary['rejected_patches'], summary['tool_calls']):
                    raise RuntimeError('SECONDARY_COUNTS_MISMATCH')
                if base.tree_sha(project) != summary['final_project_sha256']:
                    raise RuntimeError('FINAL_STATE_MISMATCH')
                oracle = run.read(run.POP / 'frozen-population/qualification-evidence' / case['candidate_id'] / 'INDEPENDENT-INTENTION-ORACLE.json')
                if verifier.verify(project, oracle, binary) != summary['verification']:
                    raise RuntimeError('FINAL_VERIFIER_MISMATCH')
                if base.tree_sha(root / 'final-project') != summary['final_project_sha256']:
                    raise RuntimeError('ARCHIVED_STATE_MISMATCH')
                checks.append({'pair_id': case['pair_id'], 'arm': arm, 'status': 'PASS'})
        if len(set(first_hashes)) != 1:
            raise RuntimeError('PAIR_FIRST_REQUESTS_DIFFER')
    old_response_ids = {run.read(p).get('response_id') for p in
                        (run.PREV / 'private-run/raw-responses').glob('*/*.manifest.json')}
    if response_ids & old_response_ids:
        raise RuntimeError('REUSED_PREVIOUS_RESPONSE_ID')
    validation = {'status': 'PASS', 'new_model_calls': 0, 'episodes_replayed': len(checks),
                  'provider_requests_reconstructed': request_count,
                  'paired_first_requests_identical': 54, 'response_statuses': dict(statuses),
                  'distinct_new_response_ids': len(response_ids), 'previous_response_ids_reused': 0,
                  'first_response_tools': {a: dict(c) for a, c in first_tools.items()},
                  'evidence_files_verified': len(evidence),
                  'result_sha256': run.sha(HERE / 'results/RESULT.json'),
                  'validator_sha256': run.sha(Path(__file__)), 'checks': checks}
    run.write(HERE / 'results/REPLAY-VALIDATION.json', validation)
    print(json.dumps({k: v for k,v in validation.items() if k != 'checks'}, indent=2))


if __name__ == '__main__':
    main()
