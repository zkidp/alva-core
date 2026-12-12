"""Read-only raw evidence reconciliation; writes only a new derived output folder."""
import argparse
import collections
import hashlib
import json
import tarfile
from pathlib import Path


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('evidence', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--archive', type=Path)
    a = ap.parse_args()
    wave = load(a.evidence/'wave-summary.json')
    config = load(a.evidence/'preflight.json')['config']
    errors, records, inventory = [], [], []
    def require(ok, label):
        if not ok:
            errors.append(label)
    for position, s in enumerate(wave['runs']):
        rid = s['id']; root = a.evidence/rid
        require(all(s[k] == v for k, v in config['schedule'][position].items()), rid+':schedule')
        require(s == load(root/'summary.json'), rid+':summary')
        totals = collections.Counter()
        names = collections.Counter()
        observed, rejected, calls = [], [], []
        request_wall = 0.0
        previous_history = None
        for p in sorted(root.glob('response-*.json')):
            n = p.stem.split('-')[-1]
            r = load(p); u = r['usage']
            require(u['total_tokens'] == u['input_tokens']+u['output_tokens'], rid+':usage:'+n)
            actual = dict(input_tokens=u['input_tokens'], output_tokens=u['output_tokens'],
                          total_tokens=u['total_tokens'], cached_input_tokens=u.get('input_tokens_details', {}).get('cached_tokens', 0))
            totals.update(actual)
            ac = load(root/f'request-accounting-{n}.json')
            require(actual == ac['usage'], rid+':accounting:'+n)
            request_wall += ac['wall_seconds']
            q = load(root/f'request-{n}.json')
            if previous_history is not None:
                require(q['input'] == previous_history, rid+':continuation:'+n)
            previous_history = q['input'] + r['output']
            for tp in sorted(root.glob(f'tool-{n}-*.json')):
                tr = load(tp)
                previous_history.append({'type':'function_call_output','call_id':tr['call']['call_id'],
                                         'output':json.dumps(tr['response'],ensure_ascii=False)})
            require(q['model'] == config['model'] and q['reasoning']['effort'] == config['reasoning'], rid+':model:'+n)
            toolnames = {t['name'] for t in q['tools']}
            require(('observe' in toolnames) == (s['arm'] == 'T+V'), rid+':arm:'+n)
            calls.extend(x['call_id'] for x in r['output'] if x['type'] == 'function_call')
        request_count = len(list(root.glob('request-[0-9]*.json')))
        require(request_count == s['metrics']['requests'], rid+':requests')
        require(len(calls) == len(set(calls)), rid+':unique-calls')
        for p in sorted(root.glob('tool-*.json')):
            t = load(p); name = t['call']['name']; names[name] += 1
            require(t['call']['call_id'] in calls, rid+':bound-call:'+p.name)
            response = t['response']
            require(len(json.dumps(response, ensure_ascii=False).encode()) == t['delivered_utf8_bytes'], rid+':bytes:'+p.name)
            if not response.get('ok', False):
                rejected.append({'artifact': p.name, 'name': name, 'error': response.get('error') or (response.get('result') or {}).get('error')})
            if name == 'observe':
                observed.append({'artifact': p.name, 'revision': response.get('source_revision'), 'ok': response.get('ok'), 'accounting': response.get('accounting')})
            bucket = 'source_bytes' if name in ('read','search') else 'observation_bytes' if name == 'observe' else 'diagnostic_bytes' if name in ('check','build','test') else None
            if bucket: totals[bucket] += t['delivered_utf8_bytes']
        for k in ('input_tokens','output_tokens','cached_input_tokens','total_tokens','source_bytes','diagnostic_bytes','observation_bytes'):
            require(totals[k] == s['metrics'][k], rid+':total:'+k)
        require(sum(names.values()) == s['metrics']['tool_calls'], rid+':tools')
        require(names['observe'] == s['metrics']['observations'], rid+':observations')
        final = load(root/'final-verification.json')
        require(final['status'] == s['verification'], rid+':verification')
        source_files = sorted((p.relative_to(root/'source').as_posix(), digest(p)) for p in (root/'source').rglob('*') if p.is_file())
        source_revision = hashlib.sha256(json.dumps(source_files, separators=(',', ':')).encode()).hexdigest()
        require(source_revision == s['final_revision'], rid+':final-source-bytes')
        first = load(root/'request-01.json')
        require(len(first['input']) == 2 and [x['role'] for x in first['input']] == ['system','user'], rid+':fresh-history')
        ident = load(root/'identity.json')
        require(ident['compiler_sha256'] == config['binary_sha256'], rid+':binary-binding')
        next_request = dict(q, input=previous_history)
        next_bytes = len(json.dumps(next_request, ensure_ascii=False).encode())
        next_admission = totals['total_tokens'] + next_bytes + config['input_reserve_overhead'] + config['max_output_tokens']
        if s['disposition'] == 'TOKEN_ADMISSION_CAP':
            require(next_bytes > config['max_request_bytes'] or next_admission > config['total_token_admission'], rid+':cap-reconstruction')
        records.append({**s, 'tool_names': dict(names), 'rejected_tools': rejected,
                        'observation_records': observed, 'provider_wall_seconds': request_wall,
                        'final_build_wall_seconds': final['build']['wall_seconds'],
                        'final_test_wall_seconds': {k:v['wall_seconds'] for k,v in final['tests'].items()},
                        'next_request_bytes': next_bytes, 'next_admission_proxy_total':next_admission,
                        'task_failure_evidence': final['tests'].get('task',{}).get('stdout'),
                        'diff_assessment': 'NO_SOURCE_CHANGE' if s['initial_revision']==s['final_revision'] else 'REQUIRES_DIFF_REVIEW'})
    require(len({r['initial_revision'] for r in records}) == 1, 'common-initial-revision')
    require(len(records)+len(wave['unstarted']) == 12, '12-fixed-positions')
    # Archive inventory excludes regenerable build products and registry copies, never raw requests.
    for p in sorted(a.evidence.rglob('*')):
        rel = p.relative_to(a.evidence)
        if any(x in ('cargo','build','final-build','__pycache__') for x in rel.parts): continue
        if p.is_file(): inventory.append({'path':rel.as_posix(), 'bytes':p.stat().st_size, 'sha256':digest(p)})
    grand = {k:sum(r['metrics'][k] for r in records) for k in ('requests','tool_calls','observations','edits','input_tokens','cached_input_tokens','output_tokens','total_tokens','source_bytes','diagnostic_bytes','observation_bytes')}
    archive_record = None
    if a.archive:
        with tarfile.open(a.archive) as archive:
            members = {m.name.split('/',1)[1]:m for m in archive.getmembers() if m.isfile()}
            require(set(members) == {x['path'] for x in inventory}, 'archive-exact-file-set')
            for x in inventory:
                if x['path'] in members:
                    require(hashlib.sha256(archive.extractfile(members[x['path']]).read()).hexdigest() == x['sha256'], 'archive:'+x['path'])
        archive_record = {'filename':a.archive.name, 'sha256':digest(a.archive), 'bytes':a.archive.stat().st_size,
                          'file_count':len(members), 'excluded':'regenerable cargo/build/final-build/__pycache__ only',
                          'storage':'outside Git; user-local delivery archive, not Private repository'}
    result = {'scope':'DEVELOPMENT_ONLY; 3 tasks, 12 fixed runs, 6 prearranged pairs',
              'runs':records, 'unstarted':wave['unstarted'], 'totals':grand,
              'validation_errors':errors, 'validation':'PASS' if not errors else 'FAIL',
              'raw_inventory_count':len(inventory), 'actual_billed_currency_cost':None,
              'archive':archive_record,
              'billing_caveat':'Actual provider usage recorded; no billing invoice or verified price bound to this wave.'}
    assert a.output.resolve() != a.evidence.resolve() and a.evidence.resolve() not in a.output.resolve().parents
    a.output.mkdir(parents=True, exist_ok=True)  # Derived-only outputs may be reproduced.
    for name, value in [('RESULTS.json',result),('RAW-EVIDENCE-MANIFEST.json',inventory)]:
        (a.output/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
    lines = ['# WF-02 per-run results', '',
             'Development-only: 3 tasks, 12 fixed positions, 6 prearranged pairs. Repetitions are not additional tasks.', '',
             '| Task | Repeat | Arm | Run | Final acceptance | Requests/tools | Input | Cached (subset) | Output | Total | Wall seconds |',
             '|---|---:|---|---|---|---|---:|---:|---:|---:|---:|']
    for r in sorted(records,key=lambda x:(x['task'],x['replicate'],x['arm'])):
        m=r['metrics']
        lines.append(f"| {r['task']} | {r['replicate']} | {r['arm']} | {r['id']} | {r['verification']} | {m['requests']}/{m['tool_calls']} | {m['input_tokens']} | {m['cached_input_tokens']} | {m['output_tokens']} | {m['total_tokens']} | {r['wall_seconds']:.2f} |")
    lines += ['', '## Full accounting', '',
              'RESULTS.json contains each disposition, unchanged/changed revision, impact submission (null means absent), tool names/rejections, observation revisions, delivered source/diagnostic/observation bytes, host CPU/wall, final build/test wall, setup wall, and actual provider usage. Byte counts are not provider tokens. Tiny signed child-CPU residuals near 1e-15 are floating-point subtraction noise; raw values are retained.', '',
              'Validator: '+result['validation']+'. Errors: '+str(errors), '',
              'Totals: '+json.dumps(grand), '',
              'Unstarted: '+str(len(wave['unstarted']))+'. Actual billed currency cost unavailable (no invoice/verified price); do not substitute token counts for a currency bill.', '']
    (a.output/'RESULTS.md').write_text('\n'.join(lines))
    print(json.dumps({'validation':result['validation'],'errors':errors,'totals':grand}))


if __name__ == '__main__': main()
