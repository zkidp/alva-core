"""Fresh-slot runner and frozen provider-lifecycle action drain for CAL4."""
from __future__ import annotations
import copy,json,tempfile
from pathlib import Path
from contract_engine import canonical,materialize,sha,tree_hash
from hidden_scorer import score
from provider_contract import build,counter_body
from tool_dispatcher import Dispatcher,visible_tree
import event_runtime,support_runtime
def write_once(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(canonical(value)+b'\n')
def write_raw_once(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(value)
class Slot:
 def __init__(self,package,binary,arm,slot,replicate,audit_root):
  self.package=package;self.binary=Path(binary);self.arm=arm;self.slot=slot;self.replicate=replicate;self.tmp=tempfile.TemporaryDirectory(prefix=f'conf-cal2-{slot:03d}-');self.root=Path(self.tmp.name);materialize(package['initial_source_tree'],self.root);self.initial=tree_hash(package['initial_source_tree']);self.dispatch=Dispatcher(self.root,self.binary,package['public_behavioral_verifier']);self.common=support_runtime.CommonPathRun(arm);self.events=event_runtime.RunState(12,120000);self.events.revisions=[self.initial];self.history=[];self.archive=Path(audit_root)/f'{slot:03d}';self.archive.mkdir(parents=True,exist_ok=False);write_once(self.archive/'identity.json',{'slot':slot,'template_id':package['template_id'],'replicate':replicate,'arm':arm,'initial_revision':self.initial})
 def request(self):
  payload=self.common.next_provider_request();body=build(self.package,self.history,payload);self.history=copy.deepcopy(body['input'])
  if payload:self.events.support(True,True,len(support_runtime.delivered_bytes(payload)),payload['payload_sha256'])
  return body,counter_body(body)
 def _auto_after_mutation(self,revision):
  check=self.dispatch.run_check_current();passed=check['check']['status']=='PASS'
  self.events.check(revision,passed,True,source='AUTO_POST_MUTATION',authoritative=True)
  const={'current_revision':revision,'check_identity':'alva-project-check-v1','exit_status':0 if passed else 2,'diagnostic_code':'CHECK_PASS' if passed else 'CHECK_FAIL','diagnostic_category':'compiler','source_path':'src','location_span':'project','diagnostic_text':check['check'].get('stderr','')[-160:]}
  if not passed:
   statuses=self.common.accept_mutation_and_check(revision=revision,check_pass=False,const_evidence=const)
   return {'source':'AUTO_POST_MUTATION','statuses':list(statuses),'check_revision':revision}
  verify=self.dispatch.run_public_current();vpassed=verify['verifier']['status']=='PASS'
  self.events.public_verify(revision,vpassed,True,source='AUTO_POST_MUTATION',authoritative=True)
  behav={'current_revision':revision,'verifier_identity':'conf-cal3-public-v1','exit_status':0 if vpassed else 2,'predicate_ids':[x['case_id'] for x in verify['verifier']['cases'] if not x['passed']],'public_input':'frozen public cases','observed_output':verify['verifier']['status'],'public_expected_relation':'all cases EQUALS'}
  statuses=self.common.accept_mutation_and_check(revision=revision,check_pass=True,public_verify_pass=vpassed,behav_evidence=behav)
  return {'source':'AUTO_POST_MUTATION','statuses':list(statuses),'check_revision':revision,'verify_revision':revision}
 def action(self,name,args,call_id):
  before=self.dispatch.revision();result=self.dispatch.call(name,args,call_id);after=self.dispatch.revision()
  if name=='edit_exact' and result.get('ok') and before!=after:
   self.events.accepted_mutation(before,after);result['automatic_evaluation']=self._auto_after_mutation(after)
  if name=='check' and result.get('ok'):
   passed=result['check']['status']=='PASS';self.events.check(after,passed,True,source='MANUAL_TOOL',authoritative=False)
  if name=='public_verifier' and result.get('ok'):
   passed=result['verifier']['status']=='PASS';self.events.record({'kind':'public_verify','revision':after,'status':'PASS' if passed else 'FAIL','evidence_available':True,'source':'MANUAL_TOOL','authoritative':False})
  write_once(self.archive/'tools'/f'{len(list((self.archive/"tools").glob("*.json")))+1:03d}.json',{'call_id':call_id,'name':name,'arguments_sha256':sha(canonical(args)),'before':before,'after':after,'result':result})
  return result
 def drain(self,response):
  status=response.get('status')
  if status=='incomplete':return {'stop':'MODEL_RESPONSE_INCOMPLETE','records':[]}
  if status!='completed':raise RuntimeError('UNMAPPED_PROVIDER_STATUS_'+str(status))
  rows=[]
  for item in response.get('output',[]):
   if item.get('type')!='function_call':continue
   try:args=json.loads(item['arguments']);r=self.action(item['name'],args,item['call_id'])
   except Exception as e:r={'ok':False,'error':type(e).__name__,'message':str(e)}
   rows.append(r)
   if r.get('terminal'):return {'stop':r['terminal'],'records':rows}
  return {'stop':None,'records':rows}
 def finish(self,reason='MODEL_FINISHED'):
  if not self.dispatch.finished:self.dispatch.finished=True
  self.events.terminate(reason);scores=score(visible_tree(self.root),self.package['hidden_acceptance'],self.package['regression_suite'],terminal=True);self.events.score_post_terminal(scores['hidden_acceptance']['status']=='PASS',scores['regression']['status']=='PASS')
  classification=self.events.classify()
  rejected=reason=='PROVIDER_PROMPT_REJECTED'
  result={'terminal':reason,'final_revision':self.dispatch.revision(),'events':self.events.events,'classification':classification,'scores':scores,'end_to_end_correct':False if rejected else classification=='END_TO_END_CORRECT','audit_subtype':'PROVIDER_PROMPT_REJECTED' if rejected else None,'correctness_denominator_included':True,'provider_cost_telemetry_missing':self.events.provider_cost_telemetry_missing,'provider_total_tokens':None if self.events.provider_cost_telemetry_missing else self.events.total_tokens,'known_provider_total_tokens':self.events.total_tokens,'generation_attempt_count':self.events.requests}
  write_once(self.archive/'result.json',result);files={p.relative_to(self.archive).as_posix():sha(p.read_bytes()) for p in sorted(self.archive.rglob('*')) if p.is_file()};write_once(self.archive/'ARCHIVE-MANIFEST.json',{'files':files,'aggregate_sha256':sha(canonical(files))});return result
 def close(self):self.tmp.cleanup()
