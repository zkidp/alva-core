from __future__ import annotations
import hashlib,json,subprocess,sys
from pathlib import Path
from generator import build_stage_b,LANES,REGIMES
H=Path(__file__).resolve().parent
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def main(private,evidence):
 private=Path(private);evidence=Path(evidence);m=json.loads((H/'STAGE-A-MANIFEST.json').read_text());summaries=[]
 for s in m['schedule']:
  p=evidence/f"{s['slot']:02}-{s['id']}"/'summary.json'
  if p.exists():summaries.append(json.loads(p.read_text()))
 cells={};selections={}
 for lane in LANES:
  cells[lane]={}
  candidates=[]
  for regime in REGIMES:
   rows=[x for x in summaries if x['lane']==lane and x['regime']==regime];valid=[x for x in rows if not x['invalid']];fails=[x for x in valid if not x['final']['final_correct']];rate=sum(x['final']['final_correct'] for x in valid)/len(valid) if valid else None;div=len({x['program_change_family'] for x in fails});invalid=len(rows)-len(valid);cell={'scheduled':4,'completed':len(rows),'valid':len(valid),'final_correct':sum(x['final']['final_correct'] for x in valid),'rate':rate,'failure_family_diversity':div,'infrastructure_invalid':invalid,'provider_requests':sum(x['metrics']['generation_requests'] for x in rows),'provider_tokens':sum(x['metrics']['actual_total'] for x in rows)};cells[lane][regime]=cell
   if len(valid)==4 and rate is not None and .25<=rate<=.85:candidates.append((abs(rate-.55),-div,-REGIMES[regime]['affected_sites'],invalid,-int(regime[1:]),regime))
  if candidates:selections[lane]=sorted(candidates)[0][-1]
 results={'schema':'alva.next-02.stage-a-results.v1','runs':summaries,'cells':cells,'preliminary_selected_regimes':selections,'selection_target':.55,'broad_window':[.25,.85]};save(H/'STAGE-A-RESULTS.json',results)
 tasks=build_stage_b(private/'stage-b',selections);q=[]
 for x in tasks:
  t=private/'stage-b'/x['id'];q.append({'id':x['id'],'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference')})
 qpass=all(x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in q)
 schedule=[]
 for i in range(8):
  for lane in LANES:
   if lane not in selections:continue
   x=next(t for t in tasks if t['lane']==lane and t['task_index']==i+1);schedule.append({'slot':len(schedule)+1,**{k:x[k] for k in ['id','lane','regime','program_change_family']}})
 sm={'schema':'alva.next-02.stage-b-manifest.v1','stage_a_results_sha256':sha(H/'STAGE-A-RESULTS.json'),'selected_regimes':selections,'task_count':len(tasks),'tasks':tasks,'schedule':schedule,'config':m['config'],'qualification':{'pass':qpass,'rows':q},'exact_regime_parameters':{l:REGIMES[r] for l,r in selections.items()},'baseline_only':True,'treatment_model_calls':0,'model_execution':'NOT_STARTED'};save(H/'STAGE-B-MANIFEST.json',sm);print(json.dumps({'stage_a':len(summaries),'selections':selections,'stage_b_tasks':len(tasks),'qualification':qpass},sort_keys=True))
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
