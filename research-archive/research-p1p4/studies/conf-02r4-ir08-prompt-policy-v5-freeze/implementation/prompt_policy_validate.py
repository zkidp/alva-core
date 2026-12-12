"""No network: real provider parsing, real Slot, real scoring and scheduler."""
import argparse
import copy
import json
import socket
from pathlib import Path
from unittest.mock import patch

from contract_engine import canonical, sha, tree_hash
from provider_contract import build
from run_calibration import Provider, ProviderPromptRejected, execute_slot, execute_schedule
from event_runtime import RunState


def write(path, value):
    with path.open('xb') as f:
        f.write(canonical(value)+b'\n')


def response(output):
    return (200, canonical({'object':'response','id':'resp_ir08_synthetic','model':'gpt-5.6-luna',
          'status':'completed','output':output,'usage':{'input_tokens':10,'output_tokens':5,'total_tokens':15}}))


class OfflineProvider(Provider):
    def __init__(self, sequence):
        super().__init__('SYNTHETIC_NO_CREDENTIAL')
        self.sequence=list(sequence);self.generation_calls=0;self.counter_calls=0
        self.request_hashes=[]

    def post(self,url,body,timeout):
        if url.endswith('/input_tokens'):
            self.counter_calls+=1
            return 200,canonical({'object':'response.input_tokens','input_tokens':10}),'synthetic-counter'
        self.generation_calls+=1;self.request_hashes.append(sha(canonical(body)))
        if not self.sequence:
            raise AssertionError('UNEXPECTED_RETRY_OR_EXTRA_GENERATION')
        status,raw=self.sequence.pop(0)
        return status,raw,'synthetic-generation'


def qualify(packages, binary, fixture, out):
    out.mkdir(exist_ok=False)
    raw=fixture.read_bytes()
    assert sha(raw)=='71ee8fa0c678db911dc5bcd0c07c55c035098185e8003587b161154a9ec8e4a9'
    p=json.loads(sorted(packages.glob('*.json'))[0].read_bytes())
    p['template_id']='IR08-PERMANENTLY-EXCLUDED-REPLAY'
    checks={};scheduler={}
    request=build(p)
    provider=OfflineProvider([(400,raw)])
    path=out/'raw-first.response.json'
    original_loads=json.loads
    parse_observed=[]
    def assert_archived(value,*args,**kwargs):
        if value==raw:
            parse_observed.append(path.exists() and path.read_bytes()==raw and path.with_suffix('.http.json').exists())
        return original_loads(value,*args,**kwargs)
    with patch('run_calibration.json.loads',side_effect=assert_archived):
        try:provider.generate(request,30,path);checks['exact_rejection_recognized']=False
        except ProviderPromptRejected as exc:
            receipt=exc.receipt
            checks['exact_rejection_recognized']=receipt['provider_disposition']=='PROMPT_POLICY_REJECTED'
            checks['missing_usage_none_not_zero']=receipt['usage'] is None and receipt['provider_cost_telemetry_missing'] is True
    checks['raw_first_precedes_parser']=bool(parse_observed) and all(parse_observed)
    checks['single_generation_attempt_no_retry']=provider.generation_calls==1
    before=path.read_bytes()
    provider2=OfflineProvider([(400,raw)])
    try:provider2.generate(request,30,path);checks['immutable_capture_no_overwrite']=False
    except FileExistsError:checks['immutable_capture_no_overwrite']=path.read_bytes()==before
    cases=[('generic_400',400,{'error':{'type':'invalid_request_error','code':'invalid_parameter'}}),
           ('missing_code',400,{'error':{'type':'invalid_request_error'}}),
           ('wrong_type',400,{'error':{'type':'other_error','code':'invalid_prompt'}}),
           ('suffix_code',400,{'error':{'type':'invalid_request_error','code':'invalid_prompt_extra'}}),
           ('http401',401,{'error':{'type':'invalid_request_error','code':'invalid_prompt'}}),
           ('http429',429,{'error':{'type':'invalid_request_error','code':'invalid_prompt'}}),
           ('http500',500,{'error':{'type':'invalid_request_error','code':'invalid_prompt'}}),
           ('malformed400',400,b'{bad'),('error_not_object',400,{'error':[]})]
    for name,status,body in cases:
        data=body if isinstance(body,bytes) else canonical(body)
        pv=OfflineProvider([(status,data)]);rp=out/(name+'.raw.json')
        try:pv.generate(request,30,rp);checks[name+'_infrastructure']=False
        except ProviderPromptRejected:checks[name+'_infrastructure']=False
        except RuntimeError as exc:checks[name+'_infrastructure']=str(exc)==f'PROVIDER_HTTP_{status}'
        checks[name+'_raw_retained']=rp.read_bytes()==data
    # Successful and missing usage are handled without confusing eligibility
    # or inferred costs with actual provider telemetry.
    with_usage=json.loads(raw);with_usage['usage']={'input_tokens':8,'output_tokens':1,'total_tokens':9}
    pv=OfflineProvider([(400,canonical(with_usage))])
    result=execute_slot(p,{'slot':1,'arm':'CTRL','replicate':1},binary,out/'with-usage',pv)
    checks['provided_usage_retained']=result['provider_total_tokens']==9 and not result['provider_cost_telemetry_missing']
    checks['provided_usage_still_rejected']=result['terminal']=='PROVIDER_PROMPT_REJECTED' and result['end_to_end_correct'] is False
    inconsistent=json.loads(raw);inconsistent['usage']={'input_tokens':8,'output_tokens':1,'total_tokens':0}
    pv=OfflineProvider([(400,canonical(inconsistent))])
    result=execute_slot(p,{'slot':1,'arm':'CTRL','replicate':1},binary,out/'bad-usage',pv)
    checks['inconsistent_usage_stays_missing']=result['provider_total_tokens'] is None and result['provider_cost_telemetry_missing']
    # End-to-end Slot/runner test: no tools may execute after the rejection.
    pv=OfflineProvider([(400,raw)])
    result=execute_slot(p,{'slot':1,'arm':'CTRL','replicate':1},binary,out/'rejected',pv)
    checks['terminal_exact']=result['terminal']=='PROVIDER_PROMPT_REJECTED'
    checks['denominator_retained']=result['correctness_denominator_included'] is True
    checks['classification_other_open']=result['classification']=='OTHER_OPEN' and result['audit_subtype']=='PROVIDER_PROMPT_REJECTED'
    checks['correctness_zero']=result['end_to_end_correct'] is False
    checks['generation_attempt_counted']=result['generation_attempt_count']==pv.generation_calls==1
    checks['no_output_or_mutation']=not (out/'rejected/001/tools').exists() and result['final_revision']==tree_hash(p['initial_source_tree'])
    checks['no_further_request_for_rejected_slot']=pv.counter_calls==1 and not pv.sequence
    event=next(e for e in result['events'] if e['kind']=='provider_request')
    checks['unknown_event_tokens_not_zero']=event['input_tokens'] is None and event['output_tokens'] is None and event['cumulative_total_tokens'] is None
    checks['unknown_exact_run_cost_not_zero']=result['provider_total_tokens'] is None and result['provider_cost_telemetry_missing'] is True
    # Strong precedence test through the real path: first repair the whole toy
    # to its reference, then reject. All diagnostic scores pass but correctness 0.
    initial=dict(p['initial_source_tree']);edits=[]
    for name,new in p['canonical_reference_tree'].items():
        old=initial[name]
        if old!=new:
            args={'revision':tree_hash(initial),'path':name,'old':old,'new':new}
            edits.append({'type':'function_call','name':'edit_exact','call_id':'edit'+str(len(edits)),
                          'arguments':canonical(args).decode()})
            initial[name]=new
    assert edits
    pv=OfflineProvider([response(edits),(400,raw)])
    result=execute_slot(p,{'slot':1,'arm':'CTRL','replicate':1},binary,out/'precedence',pv)
    checks['audit_scores_all_pass']=result['scores']['hidden_acceptance']['status']=='PASS' and result['scores']['regression']['status']=='PASS'
    checks['authoritative_check_public_pass']=any(e['kind']=='public_check' and e.get('authoritative') and e['status']=='PASS' for e in result['events']) and any(e['kind']=='public_verify' and e.get('authoritative') and e['status']=='PASS' for e in result['events'])
    checks['correctness_override_despite_all_pass']=result['end_to_end_correct'] is False and result['classification']=='OTHER_OPEN'
    checks['previous_known_cost_retained_but_total_missing']=result['known_provider_total_tokens']==15 and result['provider_total_tokens'] is None and result['generation_attempt_count']==2
    # State classifier itself enforces precedence for all 16 diagnostic states.
    for bits in range(16):
        state=RunState(12,120000)
        state.check_pass_seen=bool(bits&1);state.public_verify_pass_seen=bool(bits&2)
        state.terminate('PROVIDER_PROMPT_REJECTED');state.score_post_terminal(bool(bits&4),bool(bits&8))
        checks[f'precedence_state_{bits:02d}']=state.classify()=='OTHER_OPEN'
    # Call the very same schedule function used by main. Slot-local ordinary
    # rejection must return normally; generic HTTP failure must abort it.
    schedule=[{'slot':1,'template_id':p['template_id'],'arm':'CTRL','replicate':1},
              {'slot':2,'template_id':p['template_id'],'arm':'CONST_SUPPORT','replicate':1}]
    finish=response([{'type':'function_call','name':'finish','call_id':'finish2','arguments':'{"summary":"synthetic"}'}])
    pv=OfflineProvider([(400,raw),finish])
    execute_schedule({p['template_id']:p},schedule,binary,out/'schedule',pv)
    first=json.loads((out/'schedule/001/result.json').read_bytes())
    second=json.loads((out/'schedule/002/result.json').read_bytes())
    scheduler['rejection_closes_only_first_slot']=first['terminal']=='PROVIDER_PROMPT_REJECTED'
    scheduler['next_frozen_slot_closes']=second['terminal']=='MODEL_FINISHED'
    scheduler['two_slots_no_retry_replacement']=pv.generation_calls==2 and pv.counter_calls==2 and len(list((out/'schedule').iterdir()))==2
    scheduler['independent_initial_revision']=all(json.loads((out/'schedule'/f'{s:03d}'/'identity.json').read_bytes())['initial_revision']==tree_hash(p['initial_source_tree']) for s in (1,2))
    for name,status,body in cases[:1]+cases[4:7]:
        pv=OfflineProvider([(status,canonical(body)),finish]);root=out/('schedule-'+name)
        try:execute_schedule({p['template_id']:p},schedule,binary,root,pv);scheduler[name+'_global_hold']=False
        except RuntimeError as exc:scheduler[name+'_global_hold']=str(exc)==f'PROVIDER_HTTP_{status}' and not (root/'002').exists() and pv.generation_calls==1
    for manifest_path in out.rglob('ARCHIVE-MANIFEST.json'):
        manifest=json.loads(manifest_path.read_bytes())
        checks['archive_'+str(manifest_path.parent.relative_to(out))]=all(sha((manifest_path.parent/k).read_bytes())==v for k,v in manifest['files'].items())
    return {'status':'PASS' if all(checks.values()) and all(scheduler.values()) else 'FAIL',
            'checks':checks,'check_count':len(checks),'scheduler_checks':scheduler,'scheduler_check_count':len(scheduler),
            'fixture_sha256':sha(raw),'real_provider_calls':0,'model_generation_calls':0,'calibration_slots':0,
            'replays':'PERMANENTLY_EXCLUDED_OFFLINE_FIXTURES','v4_task_trajectory_content_used':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--packages',type=Path,required=True);p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--fixture',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--result',type=Path,required=True)
    a=p.parse_args()
    with patch.object(socket.socket,'connect',side_effect=AssertionError('NETWORK_FORBIDDEN_OFFLINE_QUALIFICATION')):
        r=qualify(a.packages,a.binary,a.fixture,a.output)
    write(a.result,r)
    print(json.dumps({'status':r['status'],'checks':r['check_count'],'scheduler_checks':r['scheduler_check_count'],
                      'failed':[k for k,v in {**r['checks'],**r['scheduler_checks']}.items() if not v]}))
    raise SystemExit(0 if r['status']=='PASS' else 2)
