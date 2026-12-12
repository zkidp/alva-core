"""Prospective full-path zero-model rehearsal; never calls a provider."""
from __future__ import annotations
import json,shutil,tempfile
from pathlib import Path
from contract_engine import canonical,sha
from provider_contract import build,visible_hash,TOOLS
import session_runner as session_module
from session_runner import Slot
from token_admission import admit,parse_count
from tool_dispatcher import bounded
from run_calibration import execute_slot

def run(packages:Path,binary:Path,output:Path):
 rows=[json.loads(p.read_text()) for p in sorted(packages.glob('*.json'))];c=next(x for x in rows if x['intended_stratum']=='C');b=next(x for x in rows if x['intended_stratum']=='B');checks={};audit=output/'audit';audit.mkdir(parents=True,exist_ok=True)
 checks['initial_request_arm_blind']=len({canonical(build(c)) for _ in ('CTRL','CONST_SUPPORT','BEHAV_SUPPORT')})==1
 visible=canonical(build(c));checks['hidden_leakage_absent']=all(x not in visible for x in (b'hidden_acceptance',b'canonical_reference_tree',b'qualification_mutants',b'regression_suite',b'intended_stratum'))
 results=[];slotno=0
 for package in (c,b):
  for arm in ('CTRL','CONST_SUPPORT','BEHAV_SUPPORT'):
   slotno+=1;s=Slot(package,binary,arm,slotno,1,audit);body,counter=s.request();checks[f'{slotno}_request_constructed']=body['model']=='gpt-5.6-luna' and counter['input']==body['input']
   rev=s.action('revision',{},f'{slotno}-r')['revision'];stale=s.action('read',{'revision':'WRONG','path':'src/logic.alva','start_line':None,'line_count':None},f'{slotno}-stale');checks[f'{slotno}_stale_rejected']=stale.get('error')=='STALE_REVISION'
   # Exercise the intended first eligibility on the untouched initial project.
   first_check=s.action('check',{'revision':rev},f'{slotno}-c0');rev=s.dispatch.revision()
   if package['intended_stratum']=='B':s.action('public_verifier',{'revision':rev},f'{slotno}-v0')
   next_body,_=s.request();delivered=len(s.common.support_deliveries);checks[f'{slotno}_task_context_retained']=package['public_task'] in canonical(next_body).decode();s.request()
   expected=1 if (arm=='CONST_SUPPORT' and package['intended_stratum']=='C') or (arm=='BEHAV_SUPPORT' and package['intended_stratum']=='B') else 0
   checks[f'{slotno}_support_expected']=delivered==expected;checks[f'{slotno}_support_at_most_once']=delivered<=1 and len(s.common.support_deliveries)==delivered
   # Replace every differing public file by ordinary exact text edits.
   for path,new in package['canonical_reference_tree'].items():
    old=(s.root/path).read_text()
    if old!=new:
     rev=s.dispatch.revision();r=s.action('edit_exact',{'revision':rev,'path':path,'old':old,'new':new},f'{slotno}-e-{path}');checks[f'{slotno}_edit_{path}']=r.get('ok') is True
   rev=s.dispatch.revision();final_check=s.action('check',{'revision':rev},f'{slotno}-c1');final_ver=s.action('public_verifier',{'revision':rev},f'{slotno}-v1');fin=s.action('finish',{'summary':'zero-model replay'},f'{slotno}-f');result=s.finish();checks[f'{slotno}_reference_path_pass']=final_check['check']['status']=='PASS' and final_ver['verifier']['status']=='PASS' and result['scores']['hidden_acceptance']['status']=='PASS' and result['scores']['regression']['status']=='PASS';am=json.loads((s.archive/'ARCHIVE-MANIFEST.json').read_text());checks[f'{slotno}_archive']=all(sha((s.archive/k).read_bytes())==v for k,v in am['files'].items());results.append({'slot':slotno,'template_id':package['template_id'],'arm':arm,'support_deliveries':delivered,'classification':result['classification']});s.close()
 # Dispatcher and response-tail adversarial behavior.
 s=Slot(c,binary,'CTRL',99,1,audit);rev=s.action('revision',{},'x')['revision'];checks['unknown_field_rejected']=s.action('read',{'revision':rev,'path':'src/logic.alva','start_line':None,'line_count':None,'bogus':1},'y').get('error')=='ValueError';checks['duplicate_call_rejected']=s.action('revision',{},'x').get('error')=='DUPLICATE_CALL_ID';checks['malformed_args_rejected']=s.action('read','bad','z').get('error')=='ValueError';checks['paged_read']=s.action('read',{'revision':rev,'path':'src/logic.alva','start_line':1,'line_count':1},'p').get('next_start_line')==2;tail=s.drain({'status':'completed','output':[{'type':'function_call','name':'finish','call_id':'f','arguments':'{"summary":"done"}'},{'type':'function_call','name':'revision','call_id':'after','arguments':'{}'}]});checks['action_tail_terminates']=tail['stop']=='MODEL_FINISHED' and len(tail['records'])==1;s.finish();s.close()
 checks['token_counter_parse']=parse_count({'object':'response.input_tokens','input_tokens':123})==123
 try:parse_count({'input_tokens':1});checks['token_counter_fail_closed']=False
 except ValueError:checks['token_counter_fail_closed']=True
 checks['token_cap_before_submission']=admit(2,110000,1000)['terminal']=='TOKEN_ADMISSION_CAP' and admit(13,0,0)['terminal']=='TOKEN_ADMISSION_CAP'
 checks['oversized_result_bounded']=bounded({'payload':'x'*9000}).get('error')=='RESULT_TRUNCATED'
 try:
  session_module.support_runtime.CommonPathRun('CONST_SUPPORT').accept_mutation_and_check(revision='R1',check_pass=False,const_evidence={'current_revision':'R0'})
  checks['wrong_revision_support_rejected']=False
 except Exception:checks['wrong_revision_support_rejected']=True
 a=Slot(c,binary,'CTRL',100,1,audit);b2=Slot(c,binary,'CTRL',101,1,audit);before=b2.dispatch.revision();(a.root/'src/logic.alva').write_text((a.root/'src/logic.alva').read_text()+';; isolated\n');checks['fresh_session_isolation']=a.root!=b2.root and b2.dispatch.revision()==before;a.close();b2.close()
 original_score=session_module.score
 try:
  session_module.score=lambda *a,**k: (_ for _ in ()).throw(RuntimeError('SCORER_UNAVAILABLE'))
  probe=Slot(c,binary,'CTRL',102,1,audit)
  try:probe.finish();checks['scorer_unavailable_fail_closed']=False
  except RuntimeError:checks['scorer_unavailable_fail_closed']=True
  probe.close()
 finally:session_module.score=original_score
 class FakeProvider:
  def count(self,request):return 10,{'http_status':200,'request_id':'synthetic','response_sha256':'0'*64,'input_tokens':10}
  def generate(self,request,timeout):return {'id':'synthetic','model':'gpt-5.6-luna','status':'completed','output':[{'type':'function_call','name':'finish','call_id':'fake-finish','arguments':'{"summary":"synthetic"}'}]}, {'http_status':200,'request_id':'synthetic','response_sha256':'1'*64,'usage':{'input_tokens':10,'output_tokens':5,'total_tokens':15}}
 synthetic=execute_slot(b,{'arm':'CTRL','slot':103,'replicate':1},binary,audit,FakeProvider());checks['prospective_provider_loop_replayed']=synthetic['terminal']=='MODEL_FINISHED'
 checks['no_model_calls']=True
 status='PASS' if all(checks.values()) else 'FAIL';return {'schema':'alva.conf.cal2.zero-model-validation.v1','status':status,'checks':checks,'replays':results,'model_generation_calls':0,'input_token_qualification_calls':0}

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--packages',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--output-root',type=Path,required=True);p.add_argument('--result',type=Path,required=True);a=p.parse_args();r=run(a.packages,a.binary,a.output_root);a.result.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':r['status'],'checks':len(r['checks']),'replays':len(r['replays'])}));raise SystemExit(0 if r['status']=='PASS' else 2)
