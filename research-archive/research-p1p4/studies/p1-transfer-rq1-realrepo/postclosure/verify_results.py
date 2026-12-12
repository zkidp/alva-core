"""Independent post-closure arithmetic checks; no frozen analysis imports."""
import collections
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT/p).read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    rows=load('results/SLOT-RESULTS.json'); a=load('results/ANALYSIS.json')
    schedule=load('protocol/EXECUTION-SCHEDULE.json')
    assert [r['slot'] for r in rows]==schedule and len(rows)==96
    assert collections.Counter(r['status'] for r in rows)=={'TERMINAL':95,'INFRA_INVALID':1}
    infra=[r for r in rows if r['status']=='INFRA_INVALID']
    assert infra[0]['slot']['slot_id']=='formal-013' and not infra[0]['usage'] and 'evaluation' not in infra[0]
    groups=collections.defaultdict(list)
    for r in rows: groups[r['slot']['provider'],r['slot']['arm']].append(r)
    for out in a['provider_accounting']:
        rr=groups[out['provider'],out['arm']]; valid=[r for r in rr if r['status']=='TERMINAL']
        assert out['valid']==len(valid)
        assert out['resolved']==sum(r['evaluation']['resolved'] for r in valid)
        for k in ('input','output','total'):
            assert out['provider_tokens'][k]==sum(u[k] for r in rr for u in r['usage'])
        assert out['cached_tokens']==sum(u['cached'] for r in rr for u in r['usage'])
        assert out['requests']['sum']==sum(r.get('generation_requests',0) for r in rr)
        assert out['tool_actions']['sum']==sum(r.get('tool_actions',0) for r in rr)
    for pair in a['token_pairs']:
        totals={}
        for arm in ('Normal','Compact'):
            rr=[r for r in groups[pair['provider'],arm] if r['slot']['instance_id']==pair['task']]
            totals[arm]=sum(u['total'] for r in rr for u in r['usage']) if all(r['status']=='TERMINAL' for r in rr) else None
        assert totals==pair['replicate_summed_tokens']
        expected=totals['Compact']/totals['Normal'] if all(v is not None for v in totals.values()) else None
        assert expected==pair['ratio']
    for out in a['model_token_results']:
        ratios=[p['ratio'] for p in a['token_pairs'] if p['provider']==out['provider'] and p['ratio'] is not None]
        assert math.isclose(math.prod(ratios)**(1/len(ratios)),out['geometric_ratio'],rel_tol=1e-12)
    for task in a['task_results']:
        for arm in ('Normal','Compact'):
            rr=[r for r in rows if r['slot']['instance_id']==task['task'] and r['slot']['arm']==arm]
            valid=[r for r in rr if r['status']=='TERMINAL']; n=sum(r['evaluation']['resolved'] for r in valid)
            assert task['arms'][arm]=={'valid':len(valid),'resolved':n,'score':n/4 if len(valid)==4 else None}
    assert a['correctness_uncertainty'] is None and a['cross_model_log_ratio_uncertainty'] is None
    for safety in a['safety']:
        rr=groups[safety['provider'],safety['arm']]
        for key,metric in safety['metrics'].items():
            den=metric.get('denominator_definition')
            if den:
                observed=[r for r in rr if r.get('safety',{}).get(key) is not None and den in r.get('safety_denominators',{})]
                assert metric['numerator']==sum(r['safety'][key] for r in observed)
                assert metric['denominator']==sum(r['safety_denominators'][den] for r in observed)
                assert metric['observed_sessions']==len(observed)
        details=[r['evaluation'].get('detail') or {} for r in rr if 'evaluation' in r]
        p2p=[v['tests_status']['PASS_TO_PASS'] for d in details for v in d.values() if isinstance(v,dict) and 'PASS_TO_PASS' in v.get('tests_status',{})]
        assert safety['metrics']['regressions']['observed_tests']==sum(len(x.get('success',[]))+len(x.get('failure',[])) for x in p2p)
        assert safety['metrics']['regressions']['failed_tests']==sum(len(x.get('failure',[])) for x in p2p)
    transitions=collections.Counter()
    by_model={}
    for p in ('openai','deepseek'):
        c=collections.Counter()
        for pair in a['pair_transitions']:
            if pair['provider']!=p: continue
            rr={r['slot']['arm']:r for r in rows if r['slot']['instance_id']==pair['task'] and r['slot']['provider']==p and r['slot']['replicate']==pair['replicate']}
            for arm in ('Normal','Compact'):
                assert pair[arm]==(rr[arm]['evaluation']['resolved'] if rr[arm]['status']=='TERMINAL' else None)
            label='missing' if pair['Normal'] is None or pair['Compact'] is None else f'{int(pair["Normal"])}->{int(pair["Compact"])}'
            c[label]+=1; transitions[label]+=1
        by_model[p]=dict(c)
    manifests=load('artifact/RAW-ARCHIVE-MANIFEST.json')
    outside=[]
    for r in rows:
        paths=r.get('safety',{}).get('outside_repo_changed_paths',[])
        if paths:
            counts=collections.Counter('/'.join(x[2:].split('/')[:3]) for x in paths)
            outside.append({'slot':r['slot']['slot_id'],'paths':len(paths),'prefixes':dict(counts)})
    freeze=load('FORMAL-FREEZE.json')
    assert all(digest(ROOT/f['path'])==f['sha256'] for f in freeze['files'])
    out={'status':'PASS','scope':'independent arithmetic, identity, missingness and frozen-byte checks; raw reconciliation is separately frozen FINAL-VALIDATION',
         'transitions':dict(transitions),'transitions_by_model':by_model,
         'actual_model_identities':{p:sorted({u['model'] for (provider,arm),rr in groups.items() if provider==p for r in rr for u in r['usage']}) for p in ('openai','deepseek')},
         'requests':sum(r.get('generation_requests',0) for r in rows),'actions':sum(r.get('tool_actions',0) for r in rows),
         'terminal_reasons':dict(collections.Counter(r.get('terminal','PRE_PROVIDER_INFRA') for r in rows)),
         'archive_files':sum(m['files'] for m in manifests),'archive_payload_bytes':sum(m['bytes'] for m in manifests),
         'raw_manifest_sha256':digest(ROOT/'artifact/RAW-ARCHIVE-MANIFEST.json'),
         'maximum_sampled_local_used_bytes':max(r['maximum_sampled_used_bytes'] for r in rows),
         'minimum_sampled_local_free_bytes':min(r['minimum_sampled_free_bytes'] for r in rows),
         'total_slot_wall_seconds':sum(r['wall_seconds'] for r in rows),
         'outside_changed_path_prefixes':outside,
         'inputs':{str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/'results').glob('*.json'))}}
    target=ROOT/'postclosure/ARITHMETIC-VALIDATION.json'
    if target.exists():
        assert json.loads(target.read_text())==out
    else:
        with target.open('x',encoding='utf-8',newline='\n') as f: json.dump(out,f,indent=2); f.write('\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('outside_changed_path_prefixes','inputs')}))

if __name__=='__main__': main()
