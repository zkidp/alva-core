"""Offline, post-hoc descriptive census. Never imports a provider transport.

Usage: python analyze.py --raw <private extracted archive root> --mini <pinned repo>
Only numeric records and hashes leave the private archive. No raw prompts or
responses are copied to this public analysis package.
"""
import argparse
import collections
import hashlib
import importlib.util
import json
from pathlib import Path
import statistics
import subprocess
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STUDY = ROOT / 'studies/p1-transfer-rq1-realrepo'
PIN = '04d809ceab9df28f9adaed044884180159172930'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def dump(name, obj): (HERE/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def dist(xs):
    xs=sorted(xs)
    def q(p):
        t=(len(xs)-1)*p; a=int(t); b=min(a+1,len(xs)-1)
        return xs[a]+(xs[b]-xs[a])*(t-a)
    return {'n':len(xs),'min':min(xs),'p10':q(.1),'p25':q(.25),'median':statistics.median(xs),'p75':q(.75),'p90':q(.9),'max':max(xs),'mean':statistics.mean(xs)} if xs else None
def summarize(rows):
    n=sum(r['normal_bytes'] for r in rows); c=sum(r['compact_bytes'] for r in rows)
    dn=sum(r['normal_bytes']*r['delivered_requests'] for r in rows)
    dc=sum(r['compact_bytes']*r['delivered_requests'] for r in rows)
    return {'events':len(rows),'normal_bytes':n,'compact_bytes':c,'byte_ratio':c/n if n else None,
            'byte_difference':c-n,'shorter':sum(r['compact_bytes']<r['normal_bytes'] for r in rows),
            'equal':sum(r['compact_bytes']==r['normal_bytes'] for r in rows),'longer':sum(r['compact_bytes']>r['normal_bytes'] for r in rows),
            'fallback':sum(r['fallback'] for r in rows),'truncated':sum(r['truncated'] for r in rows),
            'generated_not_delivered':sum(r['delivered_requests']==0 for r in rows),
            'delivery_occurrences':sum(r['delivered_requests'] for r in rows),
            'repeated_normal_bytes':dn,'repeated_compact_bytes':dc,'repeated_byte_ratio':dc/dn if dn else None,
            'event_ratio_distribution':dist([r['byte_ratio'] for r in rows]),
            'event_byte_difference_distribution':dist([r['compact_bytes']-r['normal_bytes'] for r in rows])}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--raw',type=Path,required=True);ap.add_argument('--mini',type=Path,required=True);args=ap.parse_args()
    spec=importlib.util.spec_from_file_location('frozen_renderer',STUDY/'analysis/renderers.py');renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
    cfgbytes=subprocess.check_output(['git','-C',str(args.mini),'show',PIN+':src/minisweagent/config/benchmarks/swebench.yaml'])
    template=yaml.safe_load(cfgbytes)['model']['observation_template']
    manifests=load(STUDY/'artifact/RAW-ARCHIVE-MANIFEST.json')
    observations=[];sessions=[];budgets=[];requests=[];verified_files=0
    for manifest in manifests:
        sid=manifest['slot_id'];d=args.raw/sid;mp=d/'ARCHIVE-MANIFEST.json'
        assert sha(mp)==manifest['sha256'], sid
        entries=load(mp);assert len(entries)==manifest['files']
        for e in entries:
            p=d/e['path'];assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'], str(p)
            verified_files+=1
        result=load(d/'RESULT.json');slot=result['slot'];provider=slot['provider'];arm=slot['arm']
        base={'slot_id':sid,'task':slot['instance_id'],'model':provider,'arm':arm,'repository':slot['instance_id'].split('__')[0]}
        if result['status']!='TERMINAL':
            budgets.append({**base,'status':result['status'],'terminal':result.get('terminal'),'requests':result.get('generation_requests',0),'actual_total':None,'excluded_reason':result.get('reason',result.get('exception_type'))});continue
        payloads={int(p.stem.split('-')[1]):load(p) for p in (d/'provider').glob('request-???.json')}
        all_deliveries=collections.defaultdict(list)
        for k,pay in payloads.items():
            for item in pay.get('input',pay.get('messages',[])):
                if item.get('type')=='function_call_output': all_deliveries[item['call_id']].append((k,item['output']))
                elif item.get('role')=='tool': all_deliveries[item['tool_call_id']].append((k,item['content']))
        own=[]
        for p in sorted((d/'provider').glob('observation-*.json')):
            ob=load(p);normal=renderer.normal(ob['raw'],template);compact=renderer.compact_from_normal(normal)
            assert renderer.restore_normal(renderer.parse_compact(compact))==normal
            assert ob['canonical']==renderer.parse_normal(normal)
            assert ob['rendered']==(normal if arm=='Normal' else compact)
            call=ob['action']['tool_call_id'];delivered=all_deliveries.pop(call,[])
            assert all(v==ob['rendered'] for _,v in delivered)
            r={**base,'event':p.name,'event_sha256':sha(p),'call_id_sha256':hashlib.sha256(call.encode()).hexdigest(),
               'normal_sha256':hashlib.sha256(normal.encode()).hexdigest(),'compact_sha256':hashlib.sha256(compact.encode()).hexdigest(),
               'normal_bytes':len(normal.encode()),'compact_bytes':len(compact.encode()),'normal_characters':len(normal),'compact_characters':len(compact),
               'byte_ratio':len(compact.encode())/len(normal.encode()),'character_ratio':len(compact)/len(normal),
               'fallback':'normal_text' in ob['canonical'],'truncated':'elided_characters' in ob['canonical'],
               'inverse_pass':True,'delivered_request_ordinals':[k for k,_ in delivered],'delivered_requests':len(delivered),
               'token_difference':None,'token_status':'TOKEN_EFFECT_NOT_IDENTIFIED'}
            own.append(r);observations.append(r)
        assert not all_deliveries, (sid,'unmatched tool outputs')
        sessions.append({**base,**summarize(own)})
        usage=result['usage'];assert len(usage)==len(payloads)==result['generation_requests']
        actions=[load(p) for p in sorted((d/'actions').glob('action-*-result.json'))]
        cumulative=0;crossed=[]
        for k,u in enumerate(usage,1):
            before=cumulative;cumulative+=u['total'];pay=payloads[k]
            assert u['input']+u['output']==u['total']
            raw=load(d/'provider'/f'request-{k:03d}-response.json')
            calls=([o['call_id'] for o in raw['output'] if o.get('type')=='function_call'] if provider=='openai' else [o['id'] for o in raw['choices'][0]['message'].get('tool_calls',[])])
            dispatched=[a for a in actions if a['action'].get('tool_call_id') in calls]
            rr={**base,'request':k,'pre_total':before,'post_total':cumulative,'remaining_before':240000-before,'remaining_after':240000-cumulative,'overrun':max(0,cumulative-240000),
                'usage':{x:u[x] for x in ('input','cached','output','total')},'configured_output_max':pay.get('max_output_tokens',pay.get('max_tokens')),
                'request_bytes':(d/'provider'/f'request-{k:03d}.json').stat().st_size,'returned_calls':len(calls),'dispatched_actions':len(dispatched),
                'submission_actions':sum(bool(a.get('submitted')) for a in dispatched)}
            assert before<240000 and rr['configured_output_max']==8192
            requests.append(rr)
            if cumulative>=240000:crossed.append(rr)
        budgets.append({**base,'status':result['status'],'terminal':result['terminal'],'requests':len(usage),'actions':result['tool_actions'],'actual_total':cumulative,
                        'overrun':max(0,cumulative-240000),'final_patch_bytes':result['patch_bytes'],'final_patch_sha256':result['patch_sha256'],'resolved':result['evaluation']['resolved'],
                        'final_admission':result['events'][-1].get('admission'),'crossing_requests':crossed})
    by={}
    for key in ('model','arm','repository'):
        by[key]={v:summarize([r for r in observations if r[key]==v]) for v in sorted({r[key] for r in observations})}
    summary={'scope':'POST_HOC_DESCRIPTIVE','scientific_sessions':len(sessions),'all_frozen_slots':len(manifests),'verified_files':verified_files,'overall':summarize(observations),
             'session_equal':{'byte_ratio':dist([s['byte_ratio'] for s in sessions]),'repeated_byte_ratio':dist([s['repeated_byte_ratio'] for s in sessions])},
             'grouped':by,'sessions':sessions,'tokenizer':{'status':'TOKEN_EFFECT_NOT_IDENTIFIED','reason':'No exact frozen local tokenizer provenance for either provider/model. No token-counting API invoked. UTF-8 and Unicode lengths are not tokens.'}}
    dump('REPRESENTATION-STRENGTH.json',summary);dump('OBSERVATION-RENDER-CENSUS.json',observations);dump('BUDGET-REQUEST-LEDGER.json',requests);dump('BUDGET-SESSIONS.json',budgets)
    dump('INPUT-BINDINGS.json',{'research_start':'b91684508b54ddfa4d74f6842af59c7304b923f5','private_start':'18b3df30f9d74cc99847d7a43d283bb4ac99205f',
        'files':{str(p.relative_to(ROOT)):sha(p) for p in [STUDY/'FORMAL-FREEZE.json',STUDY/'artifact/RAW-ARCHIVE-MANIFEST.json',STUDY/'analysis/renderers.py',STUDY/'analysis/transfer_runtime.py',STUDY/'analysis/run_transfer.py']},
        'upstream_commit':PIN,'upstream_config_sha256':hashlib.sha256(cfgbytes).hexdigest(),'raw_manifests':[{k:m[k] for k in ('slot_id','sha256','files','bytes')} for m in manifests]})
    print(json.dumps({'representation':summary['overall'],'session_equal':summary['session_equal'],'terminals':dict(collections.Counter(b['terminal'] for b in budgets)),'crossing_requests':sum(r['post_total']>=240000 for r in requests)},indent=2))

if __name__=='__main__':main()
