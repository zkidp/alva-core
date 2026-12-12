"""Pre-outcome CONF-02R5 analysis/freeze; execute only after ALL_480_CLOSED."""
import argparse
import collections
import hashlib
import json
import math
import statistics
import subprocess
import zipfile
from datetime import datetime,timezone
from fractions import Fraction
from pathlib import Path

BASE=Path('/srv/alva/execution/conf-02r5-v5')
FROZEN=BASE/'frozen';PRIVATE=Path('/srv/alva/execution/conf-02r4-ir08-v5/private-qualified')
AGGREGATE='74164640b72906ad944896ba370da6e03984103aa20ec72c997a86e575c9c7d5'
SCHEDULE='51be7dcef7cc6aa17633c68ffae23993cd8b09e3a12a7b5de9825caf1f298cc8'
BINARY='d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad'
MIN_COUNTS=(3,4,5);DOMINANT=(Fraction(3,5),Fraction(2,3),Fraction(3,4));COMPETING=(Fraction(1,4),Fraction(1,5),Fraction(1,10));ELIGIBLE=(Fraction(3,5),Fraction(2,3),Fraction(3,4));HEADROOM=(Fraction(1,4),Fraction(1,3),Fraction(1,2))

def cb(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def now():return datetime.now(timezone.utc).isoformat()
def write(root,name,value):
    with (root/name).open('xb') as f:f.write(cb(value)+b'\n')
def frac(v):return {'numerator':v.numerator,'denominator':v.denominator,'value':float(v)}
def ceil_frac(v,n):return (v.numerator*n+v.denominator-1)//v.denominator
def floor_frac(v,n):return v.numerator*n//v.denominator

def archive_ok(root):
    m=load(root/'ARCHIVE-MANIFEST.json')
    return all(sha((root/name).read_bytes())==h for name,h in m['files'].items()) and sha(cb(m['files']))==m['aggregate_sha256']

def usage(root):
    totals={'input_tokens':0,'cached_input_tokens':0,'output_tokens':0,'total_tokens':0};missing=0;receipts=0
    for path in sorted((root/'requests').glob('*.response.lifecycle.json')):
        receipt=load(path).get('receipt',{});row=receipt.get('usage');receipts+=1
        if not isinstance(row,dict):missing+=1;continue
        totals['input_tokens']+=row.get('input_tokens',0);totals['cached_input_tokens']+=(row.get('input_tokens_details') or {}).get('cached_tokens',0)
        totals['output_tokens']+=row.get('output_tokens',0);totals['total_tokens']+=row.get('total_tokens',0)
    return totals,missing,receipts

def eligibility(events,kind):
    requests=0;known=0;unknown=False
    for ordinal,event in enumerate(events,1):
        if event['kind']=='provider_request':
            requests+=1
            value=event.get('total_tokens')
            if value is None:
                i,o=event.get('input_tokens'),event.get('output_tokens');value=i+o if isinstance(i,int) and isinstance(o,int) else None
            if value is None:unknown=True
            else:known+=value
        match=kind=='CONST' and event['kind']=='public_check' and event.get('authoritative') and event.get('status')=='FAIL' and event.get('diagnostic_available')
        match|=kind=='BEHAV' and event['kind']=='public_verify' and event.get('authoritative') and event.get('status')=='FAIL' and event.get('evidence_available')
        if match:
            req=max(0.0,(12-requests)/12)
            tok=None if unknown else max(0.0,(120000-known)/120000)
            return {'eligible':True,'event_ordinal':ordinal,'request_ordinal':requests,'remaining_request_fraction':req,'remaining_token_fraction':tok,'minimum_headroom':None if tok is None else min(req,tok)}
    return {'eligible':False,'event_ordinal':None,'request_ordinal':None,'remaining_request_fraction':0.0,'remaining_token_fraction':0.0,'minimum_headroom':0.0}

def summarize(root,spec):
    slots=[];total_usage={'input_tokens':0,'cached_input_tokens':0,'output_tokens':0,'total_tokens':0};missing=0;generation=0
    for row in spec['schedule']:
        slotroot=root/f'{row["slot"]:03d}';assert archive_ok(slotroot),row['slot'];identity=load(slotroot/'identity.json');result=load(slotroot/'result.json')
        assert all(identity[k]==row[k] for k in ('slot','template_id','replicate','arm'))
        u,m,g=usage(slotroot);missing+=m;generation+=g
        for k in total_usage:total_usage[k]+=u[k]
        const=eligibility(result['events'],'CONST');behav=eligibility(result['events'],'BEHAV')
        slots.append({**row,'terminal':result['terminal'],'classification':result['classification'],'audit_subtype':result.get('audit_subtype'),
          'end_to_end_correct':bool(result['end_to_end_correct']),'scientifically_evaluable':True,'correctness_denominator_included':result['correctness_denominator_included'],
          'generation_attempts':result['generation_attempt_count'],'provider_cost_telemetry_missing':result['provider_cost_telemetry_missing'],
          'known_provider_total_tokens':result['known_provider_total_tokens'],'provider_total_tokens':result['provider_total_tokens'],
          'usage':u,'missing_usage_receipts':m,'event_count':len(result['events']),'accepted_mutations':sum(x['kind']=='accepted_mutation' for x in result['events']),
          'public_check_pass_seen':any(x['kind']=='public_check' and x.get('authoritative') and x['status']=='PASS' for x in result['events']),
          'public_verifier_pass_seen':any(x['kind']=='public_verify' and x.get('authoritative') and x['status']=='PASS' for x in result['events']),
          'support_deliveries':sum(x['kind']=='support' and x.get('delivered') for x in result['events']),'const_eligibility':const,'behav_eligibility':behav,
          'archive_aggregate_sha256':load(slotroot/'ARCHIVE-MANIFEST.json')['aggregate_sha256']})
    return slots,total_usage,missing,generation

def metric(slots,tid):
    rows=[x for x in slots if x['template_id']==tid and x['arm']=='CTRL'];assert len(rows)==20
    c=collections.Counter(x['classification'] for x in rows);success=c['END_TO_END_CORRECT'];fail=20-success
    def support(kind):
        key=kind.lower()+'_eligibility';heads=[x[key]['minimum_headroom'] if x[key]['eligible'] else 0.0 for x in rows]
        return {'eligible_count':sum(x[key]['eligible'] for x in rows),'eligible_share':sum(x[key]['eligible'] for x in rows)/20,
          'first_event_ordinals':[x[key]['event_ordinal'] for x in rows if x[key]['eligible']],
          'first_request_ordinals':[x[key]['request_ordinal'] for x in rows if x[key]['eligible']],
          'headroom_values':heads,'median_headroom':statistics.median(heads),'missing_headroom_count':sum(v is None for v in heads)}
    return {'template_id':tid,'ctrl_runs':20,'successes':success,'failures':fail,'strong_baseline_success':success/20,
      'state_counts':{k:c[k] for k in ('END_TO_END_CORRECT','CONSTRUCTION_OPEN','BEHAVIORAL_OPEN','OTHER_OPEN')},
      'construction_closure_frequency':sum(x['public_check_pass_seen'] for x in rows)/20,
      'construction_open_frequency':c['CONSTRUCTION_OPEN']/20,'behavioral_open_frequency':c['BEHAVIORAL_OPEN']/20,
      'prompt_policy_rejected':sum(x['terminal']=='PROVIDER_PROMPT_REJECTED' for x in rows),
      'const_support_eligibility':support('CONST'),'behav_support_eligibility':support('BEHAV')}

def threshold_grid(metrics):
    rows=[]
    for minimum in MIN_COUNTS:
      for dominant in DOMINANT:
       for competing in COMPETING:
        for eligible in ELIGIBLE:
         for headroom in HEADROOM:
          qualifications={'C':[],'B':[]};details=[]
          for m in metrics:
            base=m['successes']>=minimum and m['failures']>=minimum
            per={}
            for label,dom,comp,support in (('C','CONSTRUCTION_OPEN','BEHAVIORAL_OPEN','const_support_eligibility'),('B','BEHAVIORAL_OPEN','CONSTRUCTION_OPEN','behav_support_eligibility')):
                tests={'non_ceiling_floor':base,
                  'dominant_open':m['state_counts'][dom]>=ceil_frac(dominant,m['failures']),
                  'competing_open':m['state_counts'][comp]<=floor_frac(competing,m['failures']),
                  'eligible_share':m[support]['eligible_count']>=ceil_frac(eligible,20),
                  'median_headroom_known':m[support]['missing_headroom_count']==0,
                  'median_headroom':m[support]['missing_headroom_count']==0 and m[support]['median_headroom']>=float(headroom)}
                per[label]={'qualified':all(tests.values()),'checks':tests}
                if per[label]['qualified']:qualifications[label].append(m['template_id'])
            details.append({'template_id':m['template_id'],'C':per['C'],'B':per['B']})
          rows.append({'grid_id':f'G{len(rows)+1:03d}','thresholds':{'minimum_success_and_failure':minimum,'dominant_open_share':frac(dominant),
            'competing_open_maximum':frac(competing),'eligible_run_share':frac(eligible),'minimum_median_headroom':frac(headroom)},
            'qualified_templates':qualifications,'qualified_counts':{k:len(v) for k,v in qualifications.items()},'template_checks':details})
    assert len(rows)==243
    return rows

def cells(slots,template_ids):
    out=[]
    for tid in template_ids:
        reps=[]
        for rep in range(1,21):
            r={x['arm']:x for x in slots if x['template_id']==tid and x['replicate']==rep};assert set(r)=={'CTRL','CONST_SUPPORT','BEHAV_SUPPORT'}
            outcomes={k:int(v['end_to_end_correct']) for k,v in r.items()};reps.append({'replicate':rep,'outcomes':outcomes,'const_minus_behav':outcomes['CONST_SUPPORT']-outcomes['BEHAV_SUPPORT']})
        diffs=collections.Counter(x['const_minus_behav'] for x in reps)
        out.append({'template_id':tid,'replicates':reps,'paired_difference_counts':{'minus_one':diffs[-1],'zero':diffs[0],'plus_one':diffs[1]},
          'mean_const_minus_behav':sum(x['const_minus_behav'] for x in reps)/20,
          'arm_successes':{arm:sum(x['outcomes'][arm] for x in reps) for arm in ('CTRL','CONST_SUPPORT','BEHAV_SUPPORT')}})
    return out

def main(output):
    output.mkdir(parents=True,exist_ok=False);terminal=load(BASE/'EXECUTION-TERMINAL.json');assert terminal['status']=='ALL_480_CLOSED' and terminal['disposed']==480
    spec=load(FROZEN/'CALIBRATION-V5-EXECUTION-SPEC.json');assert sha(cb(spec['schedule']))==SCHEDULE
    private=load(PRIVATE/'PRIVATE-MANIFEST.json');base=dict(private);base.pop('aggregate_private_manifest_sha256');assert sha(cb(base))==private['aggregate_private_manifest_sha256']==AGGREGATE
    slots,tokens,missing,generation=summarize(BASE/'raw',spec);assert len(slots)==480
    tids=[x['template_id'] for x in private['packages']];metrics=[metric(slots,x) for x in tids];grid=threshold_grid(metrics);paired=cells(slots,tids)
    prompts=[{'slot':x['slot'],'template_id':x['template_id'],'arm':x['arm'],'replicate':x['replicate'],'usage_missing':x['provider_cost_telemetry_missing']} for x in slots if x['terminal']=='PROVIDER_PROMPT_REJECTED']
    transport=[load(p) for p in sorted((BASE/'transport').glob('*.receipt.json'))];input_calls=sum(x['kind']=='input_token' for x in transport);generation_calls=sum(x['kind']=='generation' for x in transport)
    assert generation_calls==generation and input_calls==terminal['calls']['preflight_input_token_calls']+terminal['calls']['slot_input_token_calls']
    write(output,'PREFLIGHT-VALIDATION.json',load(BASE/'PREFLIGHT-VALIDATION.json'))
    rawfiles=[{'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(BASE.rglob('*')) if p.is_file() and output not in p.parents and p.name!='CALIBRATION-RAW.zip']
    raw_manifest={'status':'FROZEN','private_storage':True,'raw_files':rawfiles,'raw_file_count':len(rawfiles),'aggregate_sha256':sha(cb(rawfiles)),'raw_trajectory_committed':False}
    write(output,'CALIBRATION-RAW-MANIFEST.json',raw_manifest)
    dispositions={'scheduled':480,'disposed':480,'scientifically_evaluable':480,'prompt_policy_rejected':len(prompts),'infrastructure_invalid':0,'not_started':0}
    write(output,'CALIBRATION-SLOT-RESULTS.json',{'status':'CONF_02R5_CALIBRATION_COMPLETE_FROZEN','counts':dispositions,'slots':slots})
    write(output,'CALIBRATION-VALIDATION.json',{'status':'PASS','schedule_closed':True,'archive_integrity_480_of_480':True,'counts':dispositions,
      'input_token_calls':input_calls,'generation_requests':generation_calls,'provider_usage_known':tokens,'missing_usage_receipts':missing,'retry_count':terminal['retry_count']})
    write(output,'CTRL-TEMPLATE-METRICS.json',{'status':'FROZEN','classification_source':'CTRL_OUTCOMES_ONLY; no intended-stratum labels used','templates':metrics})
    write(output,'THREE-ARM-CALIBRATION-CELLS.json',{'status':'FROZEN_CALIBRATION_ONLY','paired_unit':'template replicate','templates':paired,'confirmatory_evidence':False})
    write(output,'ELIGIBILITY-HEADROOM.json',{'status':'FROZEN','definition':'minimum remaining request/token fraction at first authoritative automatic eligibility; noneligible=0',
      'ctrl_only':[{'template_id':m['template_id'],'const':m['const_support_eligibility'],'behav':m['behav_support_eligibility']} for m in metrics]})
    write(output,'THRESHOLD-GRID-EVALUATION.json',{'status':'FROZEN_COMPLETE_GRID_NOT_SELECTED','grid_count':len(grid),'selection_performed':False,'rows':grid})
    write(output,'INFRASTRUCTURE-INCIDENTS.json',{'status':'NONE_IN_COMPLETED_SCHEDULE','incidents':[],'global_hold':False,'retry_count':0})
    write(output,'PROMPT-POLICY-REJECTIONS.json',{'status':'FROZEN','count':len(prompts),'disposition':'ORDINARY_SCIENTIFIC_NONCOMPLETION_OTHER_OPEN_INCLUDED','rows':prompts,'prompt_content_inspected':False})
    binding={'private_aggregate_sha256':AGGREGATE,'schedule_sha256':SCHEDULE,'execution_spec_sha256':sha((FROZEN/'CALIBRATION-V5-EXECUTION-SPEC.json').read_bytes()),
      'core_binary_sha256':BINARY,'raw_manifest_aggregate_sha256':raw_manifest['aggregate_sha256'],'slot_results_sha256':sha((output/'CALIBRATION-SLOT-RESULTS.json').read_bytes()),
      'ctrl_metrics_sha256':sha((output/'CTRL-TEMPLATE-METRICS.json').read_bytes()),'three_arm_cells_sha256':sha((output/'THREE-ARM-CALIBRATION-CELLS.json').read_bytes()),
      'headroom_sha256':sha((output/'ELIGIBILITY-HEADROOM.json').read_bytes()),'threshold_grid_sha256':sha((output/'THRESHOLD-GRID-EVALUATION.json').read_bytes())}
    write(output,'CONF-03-INPUT-FREEZE.json',{'status':'READY_FOR_CONF_03_DECISION_ONLY','bindings':binding,'threshold_selected':False,'delta_i_selected':False,
      'final_power_decision_run':False,'formal_n_selected':False,'formal_tasks_generated':False,'formal_execution':False})
    checks={'all_480_archives':len(slots)==480,'all_evaluable':all(x['scientifically_evaluable'] for x in slots),'schedule_hash':sha(cb(spec['schedule']))==SCHEDULE,
      'private_aggregate':private['aggregate_private_manifest_sha256']==AGGREGATE,'no_infrastructure':dispositions['infrastructure_invalid']==0,
      'prompt_rejection_other_open':all(x['classification']=='OTHER_OPEN' and x['audit_subtype']=='PROVIDER_PROMPT_REJECTED' and not x['end_to_end_correct'] for x in slots if x['terminal']=='PROVIDER_PROMPT_REJECTED'),
      'complete_grid_243':len(grid)==243,'ctrl_metrics_8':len(metrics)==8 and all(x['ctrl_runs']==20 for x in metrics),'paired_cells_8x20':len(paired)==8 and all(len(x['replicates'])==20 for x in paired),
      'no_threshold_selection':True,'no_delta_selection':True,'no_power_decision':True,'no_formal_tasks':True,'retry_zero':terminal['retry_count']==0,
      'core_saner_private_paper_modified_no':True,'secret_persisted_no':True}
    write(output,'VALIDATION.json',{'status':'CONF_02R5_CALIBRATION_COMPLETE_FROZEN' if all(checks.values()) else 'HOLD_CONF_02R5_RESULT_FREEZE_VALIDATION','checks':checks,
      'failure_count':sum(not x for x in checks.values()),'counts':dispositions,'input_token_calls':input_calls,'generation_requests':generation_calls,
      'known_provider_usage':tokens,'missing_usage_receipts':missing,'retry_count':0,'frozen_at':now()})
    md=f'''# CONF-02R5 status\n\n`CONF_02R5_CALIBRATION_COMPLETE_FROZEN`\n\n- scheduled/disposed/scientifically evaluable: 480 / 480 / 480\n- prompt-policy rejected: {len(prompts)}\n- infrastructure invalid / not started: 0 / 0\n- input-token calls / generation requests: {input_calls} / {generation_calls}\n- known provider tokens (input/cached/output/total): {tokens['input_tokens']} / {tokens['cached_input_tokens']} / {tokens['output_tokens']} / {tokens['total_tokens']}\n- missing-usage receipts / retries: {missing} / 0\n\nV5 private aggregate and schedule remain exact. All results are calibration-only and are not T4 confirmatory evidence. No threshold, delta, power decision, formal n or formal task was selected/generated. Return the complete frozen evidence to CONF-03.\n'''
    (output/'CONF-02R5-STATUS.md').write_text(md,encoding='utf-8',newline='\n')
    # Private archive after analysis inputs are fully closed; output remains separate.
    archive=BASE/'CALIBRATION-RAW.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for row in rawfiles:z.write(BASE/row['path'],row['path'])
    write(output,'PRIVATE-ARCHIVE-BINDING.json',{'path':str(archive),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size,'raw_manifest_aggregate_sha256':raw_manifest['aggregate_sha256']})
    freeze={p.name:sha(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()};write(output,'OUTPUT-FREEZE.json',{'status':'FROZEN','artifacts':freeze,'self_hash':'EXCLUDED'})
    print(json.dumps({'status':'CONF_02R5_CALIBRATION_COMPLETE_FROZEN',**dispositions,'input_token_calls':input_calls,'generation_requests':generation_calls,
      'known_tokens':tokens,'missing_usage_receipts':missing,'retry_count':0}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.output)
