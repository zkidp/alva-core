"""CAL4 common-path full-path qualification; never calls a model."""
from __future__ import annotations
import json
from pathlib import Path
from contract_engine import canonical,sha
from provider_contract import build
import session_runner as session_module
from session_runner import Slot
from token_admission import admit,parse_count
from tool_dispatcher import bounded
from run_calibration import execute_slot

ARMS=('CTRL','CONST_SUPPORT','BEHAV_SUPPORT')

def append_comment(slot,call_id):
    rev=slot.dispatch.revision();path='src/logic.alva';old=(slot.root/path).read_text();new=old+';; IR05 accepted edit\n'
    return slot.action('edit_exact',{'revision':rev,'path':path,'old':old,'new':new},call_id)

def replace_with_reference(slot,call_prefix):
    rows=[]
    for path,new in slot.package['canonical_reference_tree'].items():
        old=(slot.root/path).read_text()
        if old!=new:
            rev=slot.dispatch.revision();rows.append(slot.action('edit_exact',{'revision':rev,'path':path,'old':old,'new':new},f'{call_prefix}-{len(rows)+1}'))
    return rows

def run(packages:Path,binary:Path,output:Path):
    rows=[json.loads(p.read_text()) for p in sorted(packages.glob('*.json'))]
    c=next(x for x in rows if x['intended_stratum']=='C');b=next(x for x in rows if x['intended_stratum']=='B');cpass=next(x for x in rows if x['family']=='signature-construction')
    checks={};replays=[];audit=output/'audit';audit.mkdir(parents=True,exist_ok=True)
    checks['package_count_8']=len(rows)==8
    checks['initial_request_arm_blind']=len({canonical(build(c)) for _ in ARMS})==1
    visible=canonical(build(c));checks['hidden_leakage_absent']=all(x not in visible for x in (b'hidden_acceptance',b'canonical_reference_tree',b'qualification_mutants',b'regression_suite',b'intended_stratum'))
    slotno=0;scalar_by_shape={'C':[],'B':[]};eligibility_by_shape={'C':[],'B':[]}
    for package in (c,b):
      shape=package['intended_stratum']
      for arm in ARMS:
        slotno+=1;s=Slot(package,binary,arm,slotno,1,audit);s.request();requests_before=s.common.provider_requests
        rev=s.dispatch.revision();pre=s.action('public_verifier',{'revision':rev},f'{slotno}-pre-v')
        checks[f'{slotno}_manual_verifier_precondition']=pre=={'ok':False,'error':'CURRENT_CHECK_PASS_REQUIRED','current_revision':rev}
        checks[f'{slotno}_precondition_keeps_session_valid']=s.events.infrastructure_valid and not s.events.terminated
        edit=append_comment(s,f'{slotno}-edit');auto=edit['automatic_evaluation'];scalar_by_shape[shape].append(auto['statuses'])
        expected=['CHECK_FAIL'] if shape=='C' else ['CHECK_PASS','PUBLIC_VERIFY_FAIL']
        checks[f'{slotno}_automatic_scalar']=auto['source']=='AUTO_POST_MUTATION' and auto['statuses']==expected
        kinds=[e for e in s.events.events if e['kind'] in ('public_check','public_verify') and e.get('source')=='AUTO_POST_MUTATION']
        checks[f'{slotno}_auto_event_order']=[e['kind'] for e in kinds]==(['public_check'] if shape=='C' else ['public_check','public_verify'])
        checks[f'{slotno}_verifier_skipped_on_check_fail']=(shape!='C' or all(e['kind']!='public_verify' for e in kinds))
        before=(s.events.const_eligibility_ordinal,s.events.behav_eligibility_ordinal);eligibility_by_shape[shape].append(before)
        rev=s.dispatch.revision();manual_check=s.action('check',{'revision':rev},f'{slotno}-mc');manual_verify=s.action('public_verifier',{'revision':rev},f'{slotno}-mv')
        checks[f'{slotno}_manual_tools_ordinary']=manual_check.get('ok') is True and (manual_verify.get('ok') is True if shape=='B' else manual_verify.get('error')=='CURRENT_CHECK_PASS_REQUIRED')
        checks[f'{slotno}_manual_does_not_change_eligibility']=before==(s.events.const_eligibility_ordinal,s.events.behav_eligibility_ordinal)
        stale=s.action('public_verifier',{'revision':'STALE'},f'{slotno}-stale-v');checks[f'{slotno}_stale_verifier_ordinary']=stale.get('error')=='STALE_REVISION'
        next_body,_=s.request();checks[f'{slotno}_no_extra_request']=s.common.provider_requests==requests_before+1
        expected_delivery=int((arm=='CONST_SUPPORT' and shape=='C') or (arm=='BEHAV_SUPPORT' and shape=='B'))
        checks[f'{slotno}_delivery_exact']=len(s.common.support_deliveries)==expected_delivery
        checks[f'{slotno}_delivery_before_next_request']=('ADDITIVE_SUPPORT' in canonical(next_body).decode())==bool(expected_delivery)
        checks[f'{slotno}_support_bounded']=all(x['encoded_bytes']<=512 for x in s.common.support_deliveries)
        s.request();checks[f'{slotno}_support_at_most_once']=len(s.common.support_deliveries)<=1
        ref_edits=replace_with_reference(s,f'{slotno}-ref');checks[f'{slotno}_accepted_edits_auto_evaluated']=all('automatic_evaluation' in x for x in ref_edits)
        rev=s.dispatch.revision();final_check=s.action('check',{'revision':rev},f'{slotno}-fc');final_ver=s.action('public_verifier',{'revision':rev},f'{slotno}-fv')
        checks[f'{slotno}_pass_path']=final_check['check']['status']=='PASS' and final_ver['verifier']['status']=='PASS'
        checks[f'{slotno}_manual_repeat_no_new_support']=len(s.common.support_deliveries)<=1 and s.common.pending_payload is None
        s.action('finish',{'summary':'zero-model IR05'},f'{slotno}-finish');result=s.finish()
        checks[f'{slotno}_hidden_post_terminal']=result['scores']['hidden_acceptance']['status']=='PASS' and result['scores']['regression']['status']=='PASS'
        manifest=json.loads((s.archive/'ARCHIVE-MANIFEST.json').read_text());checks[f'{slotno}_archive']=all(sha((s.archive/k).read_bytes())==v for k,v in manifest['files'].items())
        replays.append({'slot':slotno,'template_id':package['template_id'],'arm':arm,'automatic_statuses':auto['statuses'],'eligibility':before,'support_deliveries':expected_delivery,'classification':result['classification']});s.close()
    checks['ctrl_const_behav_scalar_C_identical']=len({canonical(x) for x in scalar_by_shape['C']})==1
    checks['ctrl_const_behav_scalar_B_identical']=len({canonical(x) for x in scalar_by_shape['B']})==1
    checks['ctrl_const_behav_eligibility_C_identical']=len(set(eligibility_by_shape['C']))==1
    checks['ctrl_const_behav_eligibility_B_identical']=len(set(eligibility_by_shape['B']))==1
    p=Slot(cpass,binary,'BEHAV_SUPPORT',90,1,audit);replace_with_reference(p,'pass');checks['check_pass_verify_pass_no_eligibility']=p.events.const_eligibility_ordinal is None and p.events.behav_eligibility_ordinal is None and p.common.pending_payload is None;p.close()
    o=Slot(c,binary,'CTRL',91,1,audit);rev=o.dispatch.revision();bad=o.action('public_verifier',{'revision':rev},'o-v');checks['out_of_order_not_infrastructure_invalid']=bad.get('error')=='CURRENT_CHECK_PASS_REQUIRED' and o.events.infrastructure_valid;o.close()
    checks['token_counter_parse']=parse_count({'object':'response.input_tokens','input_tokens':123})==123
    try:parse_count({'input_tokens':1});checks['token_counter_fail_closed']=False
    except ValueError:checks['token_counter_fail_closed']=True
    checks['token_cap_before_submission']=admit(2,110000,1000)['terminal']=='TOKEN_ADMISSION_CAP' and admit(13,0,0)['terminal']=='TOKEN_ADMISSION_CAP'
    checks['oversized_result_bounded']=bounded({'payload':'x'*9000}).get('error')=='RESULT_TRUNCATED'
    a=Slot(c,binary,'CTRL',92,1,audit);b2=Slot(c,binary,'CTRL',93,1,audit);before=b2.dispatch.revision();(a.root/'src/logic.alva').write_text((a.root/'src/logic.alva').read_text()+';; isolated\n');checks['fresh_session_isolation']=a.root!=b2.root and b2.dispatch.revision()==before;a.close();b2.close()
    original=session_module.score
    try:
        session_module.score=lambda *a,**k: (_ for _ in ()).throw(RuntimeError('SCORER_UNAVAILABLE'))
        probe=Slot(c,binary,'CTRL',94,1,audit)
        try:probe.finish();checks['scorer_unavailable_fail_closed']=False
        except RuntimeError:checks['scorer_unavailable_fail_closed']=True
        probe.close()
    finally:session_module.score=original
    class FakeProvider:
        def __init__(self):self.turn=0
        def count(self,request):return 10,{'http_status':200,'request_id':'synthetic','response_sha256':'0'*64,'input_tokens':10}
        def generate(self,request,timeout,raw_path):
            self.turn+=1
            if self.turn==1:
                envelope=json.loads(request['input'][0]['content'][0]['text']);old=envelope['initial_source_tree']['src/logic.alva'];args={'revision':envelope['revision'],'path':'src/logic.alva','old':old,'new':old+';; synthetic provider edit\n'};output=[{'type':'function_call','name':'edit_exact','call_id':'fake-edit','arguments':canonical(args).decode()}]
            else:output=[{'type':'function_call','name':'finish','call_id':'fake-finish','arguments':'{"summary":"synthetic"}'}]
            raw=canonical({'object':'response','id':f'synthetic-{self.turn}','model':'gpt-5.6-luna','status':'completed','output':output,'usage':{'input_tokens':10,'output_tokens':5,'total_tokens':15}})
            from session_runner import write_raw_once,write_once
            write_raw_once(raw_path,raw);write_once(raw_path.with_suffix('.http.json'),{'http_status':200,'request_id':'synthetic','raw_sha256':sha(raw),'raw_bytes':len(raw)})
            return {'object':'response','id':f'synthetic-{self.turn}','model':'gpt-5.6-luna','status':'completed','output':output}, {'http_status':200,'request_id':'synthetic','response_sha256':sha(raw),'provider_status':'completed','raw_archive':raw_path.name,'usage':{'input_tokens':10,'output_tokens':5,'total_tokens':15}}
    provider_replays=[]
    for index,package in enumerate((c,b)):
      for arm_index,arm in enumerate(ARMS):
        slot=95+index*3+arm_index;synthetic=execute_slot(package,{'arm':arm,'slot':slot,'replicate':1},binary,audit,FakeProvider());support_events=[x for x in synthetic['events'] if x['kind']=='support'];expected=int((arm=='CONST_SUPPORT' and package['intended_stratum']=='C') or (arm=='BEHAV_SUPPORT' and package['intended_stratum']=='B'));ok=synthetic['terminal']=='MODEL_FINISHED' and len(support_events)==expected;checks[f'synthetic_provider_{package["intended_stratum"]}_{arm}']=ok;provider_replays.append({'slot':slot,'shape':package['intended_stratum'],'arm':arm,'support_events':len(support_events),'terminal':synthetic['terminal']})
    status='PASS' if all(checks.values()) else 'FAIL'
    return {'schema':'alva.conf.cal3.zero-model-validation.v1','status':status,'checks':checks,'check_count':len(checks),'replays':replays,'synthetic_provider_replay_records':provider_replays,'synthetic_provider_replays':len(provider_replays),'model_generation_calls':0,'calibration_slots':0}

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--packages',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--output-root',type=Path,required=True);p.add_argument('--result',type=Path,required=True);a=p.parse_args();r=run(a.packages,a.binary,a.output_root);a.result.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':r['status'],'checks':r['check_count'],'replays':len(r['replays'])}));raise SystemExit(0 if r['status']=='PASS' else 2)
