from __future__ import annotations
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from analyze import load_summaries,mechanical
from generator import build_b
H=Path(__file__).resolve().parent
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--private-root',type=Path,required=True);ap.add_argument('--evidence',type=Path,required=True);a=ap.parse_args();mf=json.loads((H/'STAGE-A-MANIFEST.json').read_text());rows=[]
 for s in load_summaries(a.evidence):
  t=a.private_root/'stage-a'/s['id'];mech=mechanical(a.evidence/s['id']/'workspace',t/'reference');rows.append({'id':s['id'],'regime':s['regime'],'valid':not s['invalid'],'correct':s['final']['final_correct'],'mechanical':mech,'metrics':s['metrics'],'stop':s['stop']})
 cells=[]
 for rg in ['S4','S5','S6']:
  q=[x for x in rows if x['regime']==rg];cells.append({'regime':rg,'n':len(q),'valid':sum(x['valid'] for x in q),'correct':sum(x['correct'] for x in q),'rate':sum(x['correct'] for x in q)/len(q) if q else None,'mechanical_failures':sum(x['valid'] and not x['mechanical']['complete'] for x in q),'failure_families':sorted({x['mechanical']['failure_family'] for x in q if x['mechanical']['failure_family']})})
 eligible=[x for x in cells if x['n']==4 and x['valid']==4 and .25<=x['rate']<=.75];eligible.sort(key=lambda x:(abs(x['rate']-.5),-x['mechanical_failures'],-len(x['failure_families']),-int(x['regime'][1:])))
 selected=eligible[0]['regime'] if eligible else None;save(H/'STAGE-A-RESULTS.json',{'schema':'alva.next-03.stage-a-results.v1','rows':rows,'cells':cells,'selection_window':[.25,.75],'target':.5,'selected_regime':selected,'stage_b_authorized':selected is not None})
 if selected:
  tasks=build_b(a.private_root/'stage-b',selected);q=[]
  for x in tasks:
   t=a.private_root/'stage-b'/x['id'];q.append({'id':x['id'],'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference')})
  qp=all(x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in q);schedule=[{'slot':i+1,'id':x['id'],'regime':selected,'program_change_family':x['program_change_family']} for i,x in enumerate(tasks)];base={k:mf[k] for k in ['config','research_start','operator_binding_sha256','stale_rule']};manifest={'schema':'alva.next-03.stage-b-manifest.v1',**base,'selected_regime':selected,'selection_results_sha256':hashlib.sha256((H/'STAGE-A-RESULTS.json').read_bytes()).hexdigest(),'task_count':8,'tasks':tasks,'schedule':schedule,'qualification':{'pass':qp,'rows':q},'baseline_only':True,'treatment_model_calls':0,'model_execution':'NOT_STARTED'};save(H/'STAGE-B-MANIFEST.json',manifest)
 print(json.dumps({'selected':selected,'cells':cells}))
if __name__=='__main__':main()
