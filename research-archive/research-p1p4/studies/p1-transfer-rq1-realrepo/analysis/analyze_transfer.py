"""Task-paired descriptive analysis; real unblinding requires 96 archives."""
import hashlib
import json
import math
import random
from pathlib import Path
import statistics
import sys

ROOT=Path(__file__).resolve().parents[1]

def descriptive_interval(values):
    """Fixed task-block percentile bootstrap, exploratory, no decision gate."""
    if not values or any(x is None for x in values): return None
    rng=random.Random(20260916)
    res=sorted(statistics.mean(rng.choices(values,k=len(values))) for _ in range(10000))
    return {'n_tasks':len(values),'estimate':statistics.mean(values),'percentile_95':[res[249],res[9749]],'draws':10000,'seed':20260916,'scope':'exploratory task-block resampling; no formal significance or population generalization'}

def schedule(tasks):
    pairs=[(t,p,r) for t in tasks for p in ['openai','deepseek'] for r in [1,2]]
    pairs.sort(key=lambda x:hashlib.sha256(('P1_TRANSFER_SCHEDULE_V1'+x[0]['instance_id']+x[1]+str(x[2])).encode()).hexdigest())
    slots=[]
    for index,(t,p,r) in enumerate(pairs):
        for arm in (['Normal','Compact'] if index%2==0 else ['Compact','Normal']):
            slots.append({'slot_id':f'formal-{len(slots)+1:03d}','phase':'FORMAL','pair_index':index+1,'instance_id':t['instance_id'],'repo':t['repo'],'base_commit':t['base_commit'],'problem_statement_sha256':t['problem_statement_sha256'],'provider':p,'arm':arm,'replicate':r})
    return slots

def analyze(rows):
    if len(rows)!=96 or len({r['slot']['slot_id'] for r in rows})!=96:
        raise ValueError('ALL_96_SLOTS_REQUIRED_BEFORE_ANALYSIS')
    lookup={(r['slot']['instance_id'],r['slot']['provider'],r['slot']['replicate'],r['slot']['arm']):r for r in rows}
    tasks=sorted({r['slot']['instance_id'] for r in rows})
    assert len(tasks)==12 and len(lookup)==96
    def valid(r): return r['status']=='TERMINAL' and type(r.get('evaluation',{}).get('resolved')) is bool
    def tokens(r):
        if not r.get('usage'): return None
        assert all(type(u['total']) is int and u['total']==u['input']+u['output'] for u in r['usage'])
        return sum(u['total'] for u in r['usage'])
    def measured_sum(rr, key):
        values=[r[key] for r in rr if key in r and r[key] is not None]
        return {'sum':sum(values) if values else None,'observed_sessions':len(values)}
    task_results=[]; token_pairs=[]; transitions=[]
    for t in tasks:
        effects={}
        for a in ['Normal','Compact']:
            rr=[lookup[t,p,r,a] for p in ['openai','deepseek'] for r in [1,2]]
            effects[a]={'valid':sum(valid(x) for x in rr),'resolved':sum(x['evaluation']['resolved'] is True for x in rr if valid(x)),'score':statistics.mean(x['evaluation']['resolved'] for x in rr) if all(valid(x) for x in rr) else None}
        effect=effects['Compact']['score']-effects['Normal']['score'] if all(v['score'] is not None for v in effects.values()) else None
        task_results.append({'task':t,'arms':effects,'C_minus_N':effect})
        for p in ['openai','deepseek']:
            values={a:[lookup[t,p,r,a] for r in [1,2]] for a in ['Normal','Compact']}
            totals={a:sum(tokens(x) for x in rr) if all(valid(x) and tokens(x) is not None for x in rr) else None for a,rr in values.items()}
            ratio=totals['Compact']/totals['Normal'] if totals['Compact'] and totals['Normal'] else None
            token_pairs.append({'task':t,'provider':p,'replicate_summed_tokens':totals,'ratio':ratio,'log_ratio':math.log(ratio) if ratio else None})
            for rep in [1,2]:
                n,c=lookup[t,p,rep,'Normal'],lookup[t,p,rep,'Compact']
                transitions.append({'task':t,'provider':p,'replicate':rep,'Normal':n['evaluation']['resolved'] if valid(n) else None,'Compact':c['evaluation']['resolved'] if valid(c) else None})
    models=[]
    for p in ['openai','deepseek']:
        logs=[r['log_ratio'] for r in token_pairs if r['provider']==p and r['log_ratio'] is not None]
        models.append({'provider':p,'paired_tasks':len(logs),'geometric_ratio':math.exp(statistics.mean(logs)) if logs else None,'median_ratio':statistics.median(math.exp(x) for x in logs) if logs else None,'lower':sum(x<0 for x in logs),'equal':sum(x==0 for x in logs),'higher':sum(x>0 for x in logs),'log_ratio_uncertainty':descriptive_interval(logs) if len(logs)==12 else None})
    cross=[]
    for t in tasks:
        logs=[r['log_ratio'] for r in token_pairs if r['task']==t]
        cross.append({'task':t,'mean_model_log_ratio':statistics.mean(logs) if all(x is not None for x in logs) else None})
    repos=[]
    for repo in sorted({r['slot']['repo'] for r in rows}):
        subset=[r for r in rows if r['slot']['repo']==repo]
        per_provider=[]
        for p in ['openai','deepseek']:
            rr=[r for r in subset if r['slot']['provider']==p]
            repo_tasks={r['slot']['instance_id'] for r in rr}
            logs=[x['log_ratio'] for x in token_pairs if x['provider']==p and x['task'] in repo_tasks and x['log_ratio'] is not None]
            per_provider.append({'provider':p,'paired_tasks':len(logs),'geometric_token_ratio':math.exp(statistics.mean(logs)) if logs else None,'arms':{a:{'sessions':len([r for r in rr if r['slot']['arm']==a]),'valid':sum(valid(r) for r in rr if r['slot']['arm']==a),'resolved':sum(r['evaluation']['resolved'] is True for r in rr if r['slot']['arm']==a and valid(r)),'tools':measured_sum([r for r in rr if r['slot']['arm']==a],'tool_actions'),'failed_actions':measured_sum([r.get('safety',{}) for r in rr if r['slot']['arm']==a],'failed_actions')} for a in ['Normal','Compact']}})
        repos.append({'repo':repo,'models':per_provider})
    accounting=[]
    safety=[]
    for p in ['openai','deepseek']:
        for a in ['Normal','Compact']:
            rr=[r for r in rows if r['slot']['provider']==p and r['slot']['arm']==a]
            available=[r for r in rr if tokens(r) is not None]
            accounting.append({'provider':p,'arm':a,'sessions':len(rr),'valid':sum(valid(r) for r in rr),'resolved':sum(r.get('evaluation',{}).get('resolved') is True for r in rr if valid(r)),'usage_available_sessions':len(available),'provider_tokens':{k:sum(u[k] for r in available for u in r['usage']) if available else None for k in ['input','output','total']},'cached_tokens':sum(u['cached'] for r in available for u in r['usage']) if available and all(u.get('cached') is not None for r in available for u in r['usage']) else None,'requests':measured_sum(rr,'generation_requests'),'tool_actions':measured_sum(rr,'tool_actions'),'wall_seconds':measured_sum(rr,'wall_seconds'),'patch_bytes':measured_sum(rr,'patch_bytes'),'churn':{k:measured_sum([r.get('churn',{}) for r in rr],k) for k in ['files_touched','lines_added','lines_deleted','mutation_like_actions','test_check_actions','git_inspections']}})
            sm={'provider':p,'arm':a,'sessions':len(rr),'observed_safety_sessions':sum('safety' in r for r in rr),'metrics':{}}
            denominators={'failed_actions':'observed_action_results','timeouts':'dispatched_actions','invalid_calls':'returned_responses','patch_extraction_failure':'patch_extraction_attempts','diff_check_failure':'diff_check_attempts','empty_patch':'extracted_predictions','binary_patch':'extracted_predictions','large_patch':'extracted_predictions'}
            for key,den in denominators.items():
                observed=[r for r in rr if r.get('safety',{}).get(key) is not None and den in r.get('safety_denominators',{})]
                sm['metrics'][key]={'numerator':sum(r['safety'][key] for r in observed) if observed else None,'denominator':sum(r['safety_denominators'][den] for r in observed) if observed else None,'denominator_definition':den,'observed_sessions':len(observed),'sessions_with_event':sum(bool(r['safety'][key]) for r in observed)}
            outside=[r['safety']['outside_repo_changed_paths'] for r in rr if r.get('safety',{}).get('outside_repo_changed_paths') is not None]
            sm['metrics']['outside_repo_changed_paths']={'numerator':sum(len(x) for x in outside) if outside else None,'denominator':len(outside),'sessions_with_event':sum(bool(x) for x in outside),'detection':'final layer changed paths; not complete write history'}
            patches=[r['evaluation']['patch_apply_failure'] for r in rr if r.get('evaluation',{}).get('patch_apply_failure') is not None]
            sm['metrics']['patch_apply_failure']={'numerator':sum(patches) if patches else None,'denominator':len(patches),'observed_sessions':len(patches)}
            regressions=[]
            for r in rr:
                detail=r.get('evaluation',{}).get('detail') or {}
                per_instance=detail.get(r['slot']['instance_id'],{})
                p2p=per_instance.get('tests_status',{}).get('PASS_TO_PASS')
                if p2p is not None: regressions.append(p2p)
            sm['metrics']['regressions']={'failed_tests':sum(len(d.get('failure',[])) for d in regressions) if regressions else None,'observed_tests':sum(len(d.get('failure',[]))+len(d.get('success',[])) for d in regressions),'observed_sessions':len(regressions)}
            attempted=[r for r in rr if r.get('evaluation')]
            sm['metrics']['evaluator_infrastructure_failure']={'numerator':sum(r['evaluation'].get('status','').startswith('INFRA_') for r in attempted),'denominator':len(attempted)}
            sm['metrics']['unresolved_task']={'numerator':sum(r['evaluation']['resolved'] is False for r in rr if valid(r)),'denominator':sum(valid(r) for r in rr)}
            safety.append(sm)
    return {'accounting':{'scheduled':96,'terminal':sum(r['status']=='TERMINAL' for r in rows),'infra_invalid':sum(r['status']=='INFRA_INVALID' for r in rows),'pairs':48},'task_results':task_results,'correctness_uncertainty':descriptive_interval([t['C_minus_N'] for t in task_results]),'cross_model_log_ratio_uncertainty':descriptive_interval([t['mean_model_log_ratio'] for t in cross]),'model_token_results':models,'token_pairs':token_pairs,'task_cross_model_log_ratios':cross,'pair_transitions':transitions,'repo_results':repos,'provider_accounting':accounting,'safety':safety,'claim_scope':'descriptive prospective transfer; no significance or universal generalization'}

def dry_run():
    tasks=json.loads((ROOT/'population/QUALIFIED-POPULATION.json').read_text())['tasks']
    ss=schedule(tasks); assert len(ss)==96
    rows=[]
    for s in ss:
        total=100 if s['arm']=='Normal' else 80
        rows.append({'slot':s,'status':'TERMINAL','generation_requests':2,'tool_actions':2,'wall_seconds':1,'patch_bytes':10,'churn':{'files_touched':1,'lines_added':2,'lines_deleted':1},'safety':{'failed_actions':1,'timeouts':0,'invalid_calls':0,'empty_patch':False},'safety_denominators':{'observed_action_results':2,'dispatched_actions':2,'returned_responses':2,'extracted_predictions':1},'usage':[{'input':total-10,'output':10,'cached':5,'total':total}],'evaluation':{'resolved':s['pair_index']%2==0}})
    out=analyze(rows)
    assert all(abs(m['geometric_ratio']-.8)<1e-10 for m in out['model_token_results'])
    assert len(out['token_pairs'])==24 and all(t['C_minus_N']==0 for t in out['task_results'])
    assert all(x['metrics']['failed_actions']['numerator']==24 and x['metrics']['failed_actions']['denominator']==48 for x in out['safety'])
    assert all(x['metrics']['binary_patch']['numerator'] is None for x in out['safety'])
    assert all(x['requests']['sum']==48 and x['churn']['files_touched']['sum']==24 for x in out['provider_accounting'])
    rows[0]['status']='INFRA_INVALID'; rows[0]['evaluation']['resolved']=None
    invalid=analyze(rows); assert invalid['accounting']['infra_invalid']==1
    assert sum(p['ratio'] is None for p in invalid['token_pairs'])==1
    del rows[0]['evaluation']; del rows[0]['usage']
    assert analyze(rows)['accounting']['infra_invalid']==1
    p=ROOT/'protocol/EXECUTION-SCHEDULE-DRAFT.json'; p.write_text(json.dumps(ss,indent=2)+'\n',encoding='utf-8',newline='\n')
    (ROOT/'analysis/DRY-RUN.json').write_text(json.dumps({'status':'PASS','synthetic_only':True,'sessions':96,'pairs':48,'task_model_token_pairs':24,'missing_infrastructure_outcomes_not_imputed':True,'generation_calls':0},indent=2)+'\n',encoding='utf-8',newline='\n')
    print('ANALYSIS_DRY_RUN_PASS')

if __name__=='__main__':
    if sys.argv[1:]!=['--dry-run']: raise SystemExit('No real unblinding entry point before formal freeze')
    dry_run()
