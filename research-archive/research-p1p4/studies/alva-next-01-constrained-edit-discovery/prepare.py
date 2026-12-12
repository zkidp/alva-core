from __future__ import annotations
import hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
from build_calibration_pool import build,REGIMES
from calibration_runtime import Host,revision
H=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def status(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def main(private):
 private=Path(private);rows=build(private/'calibration')
 qualifications=[]
 for row in rows:
  t=private/'calibration'/row['id'];b=t/'baseline';r=t/'reference'
  qualifications.append({'id':row['id'],'baseline_public':status(t/'PUBLIC.py',b),'baseline_hidden':status(t/'HIDDEN.py',b),'baseline_regression':status(t/'REGRESSION.py',b),'reference_public':status(t/'PUBLIC.py',r),'reference_hidden':status(t/'HIDDEN.py',r),'reference_regression':status(t/'REGRESSION.py',r)})
 schedule=[]
 # Fixed regime-balanced, family-interleaved order, unrelated to outcomes.
 for k in range(8):
  for regime in ['D1','D2','D3','D4']:
   row=next(x for x in rows if x['regime']==regime and (x['ordinal']-1)%8==k)
   schedule.append({'slot':len(schedule)+1,'id':row['id'],'regime':regime,'task_family':row['task_family'],'program_change_family':row['program_change_family']})
 cfg={'model':'gpt-5.6-luna','reasoning':'high','limits':{'requests':24,'tools':80,'tokens':240000,'output':8192,'bytes':131072,'wall':1800,'timeout':180},'responses_endpoint':'https://api.openai.com/v1/responses','counter_endpoint':'https://api.openai.com/v1/responses/input_tokens'}
 qpass=all(x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in qualifications)
 manifest={'schema':'alva.next-01.baseline-calibration-manifest.v1','research_start':'59d1de8fa781d366dc44f143a0242b5a4d1c969c','task_count':32,'generation_regimes':REGIMES,'tasks':rows,'schedule':schedule,'config':cfg,'qualification':{'pass':qpass,'rows':qualifications},'runner_hashes':{p.name:sha(p) for p in [H/'run_calibration_slot.py',H/'calibration_runtime.py',H/'SYSTEM-PROMPT.txt',H/'build_calibration_pool.py']},'model_execution':'NOT_STARTED','outcome_independent_population':True,'calibration_tasks_ineligible_for_treatment_evaluation':True}
 save(H/'BASELINE-CALIBRATION-MANIFEST.json',manifest);print(json.dumps({'pass':qpass,'tasks':len(rows)},sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
