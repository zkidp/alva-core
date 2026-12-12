from __future__ import annotations
import hashlib,json,subprocess,sys
from pathlib import Path
from generator import build_a,REGIMES
H=Path(__file__).resolve().parent;N1=H.parent/'alva-next-01-constrained-edit-discovery'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def main(private):
 expected='5aca9c084a004ec720d52b2d94afc5be6c57388c43c9b54e5c47a4e40baaaf63';actual=sha(N1/'prototype'/'operators.py');zero=json.loads((N1/'ZERO-MODEL-RESULTS.json').read_text())['operators']['CHANGE_SIGNATURE'];binding={'schema':'alva.next-03.change-signature-binding.v1','operator_sha256':actual,'expected_sha256':expected,'bytes_match':actual==expected,'mechanical_coverage':zero['mechanical_coverage'],'semantic_guess_rate':zero['semantic_guess_rate'],'accepted_stale_writes':zero['accepted_stale_writes'],'partial_applications':zero['partial_applications'],'dangling_references':zero['dangling_references'],'revision_bound_transaction':True,'stale_external_revision_fails_closed':True,'gate_pass':actual==expected and zero['mechanical_coverage']==1.0 and zero['semantic_guess_rate']==0};save(H/'CHANGE-SIGNATURE-BINDING.json',binding)
 if not binding['gate_pass']:raise SystemExit('OPERATOR_CHANGE_REQUIREMENT')
 private=Path(private);tasks=build_a(private/'stage-a');q=[]
 for x in tasks:
  t=private/'stage-a'/x['id'];q.append({'id':x['id'],'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference')})
 qpass=all(x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in q);schedule=[]
 for i in range(4):
  for r in REGIMES:
   x=next(t for t in tasks if t['regime']==r and t['task_index']==i+1);schedule.append({'slot':len(schedule)+1,'id':x['id'],'regime':r,'program_change_family':x['program_change_family']})
 cfg={'model':'gpt-5.6-luna','reasoning':'high','limits':{'requests':24,'tools':80,'tokens':240000,'output':8192,'bytes':131072,'wall':1800,'timeout':180},'responses_endpoint':'https://api.openai.com/v1/responses','counter_endpoint':'https://api.openai.com/v1/responses/input_tokens'};manifest={'schema':'alva.next-03.stage-a-manifest.v1','research_start':'6640cd259f65b72d5f8aaf9103c3343ba6e4c03a','stale_root_cause_sha256':sha(H/'STALE-ROOT-CAUSE.json'),'stale_rule':json.loads((H/'STALE-ROOT-CAUSE.json').read_text())['prospective_stale_rule'],'operator_binding_sha256':sha(H/'CHANGE-SIGNATURE-BINDING.json'),'task_count':12,'tasks':tasks,'schedule':schedule,'config':cfg,'qualification':{'pass':qpass,'rows':q},'runner_hashes':{p.name:sha(p) for p in [H/'run_slot.py',H/'revision_guard.py',H/'generator.py',H/'SYSTEM-PROMPT.txt']},'baseline_only':True,'treatment_model_calls':0,'model_execution':'NOT_STARTED'};save(H/'STAGE-A-MANIFEST.json',manifest);print(json.dumps({'binding':binding['gate_pass'],'qualification':qpass,'tasks':len(tasks)}))
if __name__=='__main__':main(sys.argv[1])
