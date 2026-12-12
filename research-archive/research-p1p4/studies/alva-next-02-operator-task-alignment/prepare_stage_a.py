from __future__ import annotations
import hashlib,json,subprocess,sys
from pathlib import Path
from generator import build_stage_a,LANES,REGIMES
H=Path(__file__).resolve().parent;N1=H.parent/'alva-next-01-constrained-edit-discovery'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def main(private):
 expected={'operators.py':'5aca9c084a004ec720d52b2d94afc5be6c57388c43c9b54e5c47a4e40baaaf63','run_fixtures.py':'9ba0ef61985064a1845aec2fa36f08032f1a32ce3169abe936cc1f7bc3e7839a'};actual={k:sha(N1/'prototype'/k) for k in expected};zero=json.loads((N1/'ZERO-MODEL-RESULTS.json').read_text());gates={op:{'mechanical_coverage':zero['operators'][op]['mechanical_coverage'],'semantic_guess_rate':zero['operators'][op]['semantic_guess_rate'],'accepted_stale_writes':zero['operators'][op]['accepted_stale_writes'],'partial_applications':zero['operators'][op]['partial_applications'],'dangling_references':zero['operators'][op]['dangling_references']} for op in LANES};bindings={'schema':'alva.next-02.operator-bindings.v1','next_01_commit':'ae73b79e31a107c33ec2ce030ded13cffa5d637a','prototype_hashes':actual,'expected_hashes':expected,'bytes_match':actual==expected,'inherited_gates':gates,'gate_pass':actual==expected and all(x['mechanical_coverage']==1.0 and x['semantic_guess_rate']==0 and x['accepted_stale_writes']==0 and x['partial_applications']==0 and x['dangling_references']==0 for x in gates.values())};save(H/'OPERATOR-BINDINGS.json',bindings)
 if not bindings['gate_pass']:raise SystemExit('HOLD_OPERATOR_BINDING')
 private=Path(private);tasks=build_stage_a(private/'stage-a');q=[]
 for x in tasks:
  t=private/'stage-a'/x['id'];q.append({'id':x['id'],'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference')})
 qpass=all(x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in q)
 schedule=[]
 # Regime-major, task-index/lane interleaving; fixed before outcomes.
 for regime in REGIMES:
  for i in range(4):
   for lane in LANES:
    x=next(t for t in tasks if t['regime']==regime and t['lane']==lane and t['task_index']==i+1);schedule.append({'slot':len(schedule)+1,**{k:x[k] for k in ['id','lane','regime','program_change_family']}})
 cfg={'model':'gpt-5.6-luna','reasoning':'high','limits':{'requests':24,'tools':80,'tokens':240000,'output':8192,'bytes':131072,'wall':1800,'timeout':180},'responses_endpoint':'https://api.openai.com/v1/responses','counter_endpoint':'https://api.openai.com/v1/responses/input_tokens'}
 manifest={'schema':'alva.next-02.stage-a-manifest.v1','research_start':'ae73b79e31a107c33ec2ce030ded13cffa5d637a','operator_bindings_sha256':sha(H/'OPERATOR-BINDINGS.json'),'task_count':48,'tasks':tasks,'schedule':schedule,'config':cfg,'qualification':{'pass':qpass,'rows':q},'runner_hashes':{p.name:sha(p) for p in [H/'run_slot.py',H/'generator.py',H/'SYSTEM-PROMPT.txt']},'baseline_only':True,'treatment_model_calls':0,'outcome_independent':True,'model_execution':'NOT_STARTED'};save(H/'STAGE-A-MANIFEST.json',manifest);print(json.dumps({'bindings':bindings['gate_pass'],'qualification':qpass,'tasks':len(tasks)}))
if __name__=='__main__':main(sys.argv[1])
