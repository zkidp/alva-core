from __future__ import annotations
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from analyze import mechanical,summaries
from generator_v2 import generate,materialize
H=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(H/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--private-root',type=Path,required=True);ap.add_argument('--evidence',type=Path,required=True);a=ap.parse_args();mf=json.loads((H/'STAGE-A-MANIFEST.json').read_text());byid={x['id']:x for x in mf['tasks']};rows=[]
 for s in summaries(a.evidence):
  t=a.private_root/'stage-a'/s['id'];m=mechanical(a.evidence/s['id']/'workspace',t/'reference');x=byid[s['id']];rows.append({'id':s['id'],'seed':x['seed'],'regime':s['regime'],'archetype':x['archetype'],'combined_family_fingerprint':x['fingerprints']['combined_family'],'program_topology_fingerprint':x['fingerprints']['program_topology'],'valid':not s['invalid'],'final_correct':s['final']['final_correct'],'mechanical':m,'stop':s['stop'],'metrics':s['metrics']})
 cells=[]
 for rg in ['V2-S5','V2-S6','V2-S7']:
  q=[x for x in rows if x['regime']==rg];cells.append({'regime':rg,'n':len(q),'valid':sum(x['valid'] for x in q),'final_correct':sum(x['final_correct'] for x in q),'rate':sum(x['final_correct'] for x in q)/len(q),'nonstale_mechanical_failures':sum(x['valid'] and not x['final_correct'] and not x['mechanical']['complete'] and x['metrics']['genuine_stale_conflicts']==0 for x in q),'combined_family_count':len({x['combined_family_fingerprint'] for x in q}),'topology_count':len({x['program_topology_fingerprint'] for x in q}),'nonaddressable_failures':sum(x['valid'] and not x['final_correct'] and x['mechanical']['complete'] for x in q)})
 eligible=[x for x in cells if x['valid']==4 and .25<=x['rate']<=.75];eligible.sort(key=lambda x:(abs(x['rate']-.5),-x['nonstale_mechanical_failures'],-x['combined_family_count'],-x['topology_count'],x['nonaddressable_failures'],-int(x['regime'][-1])));selected=eligible[0]['regime'] if eligible else None;save('STAGE-A-RESULTS.json',{'schema':'alva.next-04.stage-a-results.v1','rows':rows,'cells':cells,'selected_regime':selected,'stage_b_authorized':selected is not None})
 if selected:
  prior={x['combined_family_fingerprint'] for x in rows};qm=json.loads((H/'DIVERSITY-QUALIFICATION-MANIFEST.json').read_text());prior|={x['fingerprints']['combined_family'] for x in qm['task_rows']};tasks=[];q=[]
  for i,seed in enumerate(range(5300,5308),1):
   pkg=generate(seed,selected);tid=f'N4-B-{selected}-{i:02}';meta=materialize(a.private_root/'stage-b'/tid,pkg);t=a.private_root/'stage-b'/tid;row={'id':tid,'seed':seed,'regime':selected,'archetype':pkg['topology']['archetype'],'program_change_family':pkg['fingerprints']['combined_family'],'fingerprints':pkg['fingerprints'],'topology':pkg['topology'],'contract':pkg['contract'],**{k:meta[k] for k in ['initial_tree_sha256','reference_tree_sha256','task_sha256','public_sha256','hidden_sha256','regression_sha256']}};tasks.append(row);q.append({'id':tid,'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference')})
  fresh=all(x['fingerprints']['combined_family'] not in prior for x in tasks) and len({x['fingerprints']['combined_family'] for x in tasks})==8;qp=fresh and all(x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in q);schedule=[{'slot':i+1,'id':x['id'],'regime':selected,'seed':x['seed'],'archetype':x['archetype'],'combined_family_fingerprint':x['fingerprints']['combined_family']} for i,x in enumerate(tasks)];save('STAGE-B-MANIFEST.json',{'schema':'alva.next-04.stage-b-manifest.v1','selected_regime':selected,'selection_results_sha256':sha(H/'STAGE-A-RESULTS.json'),'generator_v2_sha256':mf['generator_v2_sha256'],'operator_sha256':mf['operator_sha256'],'scoring_sha256':mf['scoring_sha256'],'revision_guard_sha256':mf['revision_guard_sha256'],'tasks':tasks,'task_count':8,'schedule':schedule,'qualification':{'pass':qp,'fresh_combined_families':fresh,'rows':q},'config':mf['config'],'runner_sha256':mf['runner_sha256'],'baseline_only':True,'treatment_model_calls':0,'model_execution':'NOT_STARTED'})
 print(json.dumps({'selected':selected,'cells':cells},sort_keys=True))
if __name__=='__main__':main()
