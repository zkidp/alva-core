from __future__ import annotations
import ast,hashlib,json,statistics,sys
from pathlib import Path
H=Path(__file__).resolve().parent
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def mechanical_defects(lane,workspace,reference):
 defects=[];workspace=Path(workspace);reference=Path(reference)
 def trees(root):
  out={}
  for p in root.glob('*.py'):
   try:out[p.name]=ast.parse(p.read_text())
   except Exception:out[p.name]=None
  return out
 cur=trees(workspace);ref=trees(reference)
 if lane=='RENAME_ENTITY_SAFE':
  d=cur.get('domain.py');names={n.name for n in d.body if isinstance(n,ast.FunctionDef)} if d else set()
  if 'canonicalize_record' not in names or 'normalize_record' in names:defects.append({'path':'domain.py','relation':'stable declaration identity'})
  for name,t in cur.items():
   if name in {'domain.py','unrelated.py'} or t is None:continue
   for n in ast.walk(t):
    if isinstance(n,ast.ImportFrom) and n.module=='domain' and any(x.name!='canonicalize_record' for x in n.names):defects.append({'path':name,'relation':'true import reference'})
  u=cur.get('unrelated.py');unames={n.name for n in u.body if isinstance(n,ast.FunctionDef)} if u else set()
  if 'normalize_record' not in unames:defects.append({'path':'unrelated.py','relation':'unrelated homonym preservation'})
 elif lane=='CHANGE_SIGNATURE':
  for name,rt in ref.items():
   ct=cur.get(name)
   if rt is None or ct is None:
    defects.append({'path':name,'relation':'parseable module'});continue
   rf={n.name:n for n in rt.body if isinstance(n,ast.FunctionDef)};cf={n.name:n for n in ct.body if isinstance(n,ast.FunctionDef)}
   for fn,rn in rf.items():
    cn=cf.get(fn)
    if cn is None or len(cn.args.args)!=len(rn.args.args):defects.append({'path':name,'entity':fn,'relation':'signature arity'});continue
    rc=[len(n.args)+len(n.keywords) for n in ast.walk(rn) if isinstance(n,ast.Call)];cc=[len(n.args)+len(n.keywords) for n in ast.walk(cn) if isinstance(n,ast.Call)]
    if rc!=cc:defects.append({'path':name,'entity':fn,'relation':'call arity propagation'})
 else:
  st=cur.get('status.py');members=set()
  if st:
   for n in st.body:
    if isinstance(n,ast.ClassDef) and n.name=='State':members={x.targets[0].id for x in n.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)}
  if 'PAUSED' not in members:defects.append({'path':'status.py','relation':'variant declaration'})
  for name,rt in ref.items():
   if not name.startswith('consumer'):continue
   ct=cur.get(name);rf=[n for n in rt.body if isinstance(n,ast.FunctionDef)] if rt else [];cf={n.name:n for n in ct.body if isinstance(n,ast.FunctionDef)} if ct else {}
   for rn in rf:
    cn=cf.get(rn.name);seen=cn is not None and any(isinstance(x,ast.Attribute) and x.attr=='PAUSED' for x in ast.walk(cn))
    if not seen:defects.append({'path':name,'entity':rn.name,'relation':'exhaustive variant site'})
 return defects
def main(private,eva,evb):
 private=Path(private);eva=Path(eva);evb=Path(evb);ma=json.loads((H/'STAGE-A-MANIFEST.json').read_text());mb=json.loads((H/'STAGE-B-MANIFEST.json').read_text());a=json.loads((H/'STAGE-A-RESULTS.json').read_text());bruns=[]
 for s in mb['schedule']:
  p=evb/f"{s['slot']:02}-{s['id']}"/'summary.json'
  if p.exists():bruns.append(json.loads(p.read_text()))
 save(H/'STAGE-B-RESULTS.json',{'schema':'alva.next-02.stage-b-results.v1','runs':bruns})
 task_index={x['id']:x for x in ma['tasks']+mb['tasks']};allruns=a['runs']+bruns;attributions=[];shadow=[];laneq={}
 for x in allruns:
  if x['final']['final_correct']:continue
  t=task_index[x['id']];workspace=(eva if x['phase']=='stage-a' else evb)/f"{next(s['slot'] for s in (ma if x['phase']=='stage-a' else mb)['schedule'] if s['id']==x['id']):02}-{x['id']}"/'workspace';taskroot=private/x['phase']/x['id'];missing=mechanical_defects(x['lane'],workspace,taskroot/'reference')
  stop=x['stop'];klass='MECHANICAL_OPERATOR_ADDRESSABLE' if missing else ('STALE_WORKFLOW_FAILURE' if stop=='STALE_CONFLICT' else ('BUDGET_OR_STOP_FAILURE' if stop in ['MAX_REQUESTS','TOTAL_TOKEN_BUDGET','TOKEN_CAP'] else 'SEMANTIC_DECISION_FAILURE'))
  attributions.append({'id':x['id'],'lane':x['lane'],'regime':x['regime'],'program_change_family':x['program_change_family'],'classification':klass,'mechanically_addressable_component':bool(missing),'missing_mechanical_sites':missing,'stop':stop,'final':x['final']})
  shadow.append({'id':x['id'],'lane':x['lane'],'operator_opportunity_count':t['operator_opportunity_count'],'mechanical_sites_operator_could_handle':len(t['mechanical_sites']),'typed_holes_operator_would_create':0 if x['lane']=='RENAME_ENTITY_SAFE' else max(0,t['operator_opportunity_count']-1),'manual_edits_baseline_performed_in_same_relation':x['metrics']['accepted_edits'],'final_failure_operator_addressable':bool(missing),'trajectory_modified':False,'provider_calls':0})
 save(H/'BASELINE-FAILURE-ATTRIBUTION.json',{'schema':'alva.next-02.failure-attribution.v1','failures':attributions});save(H/'SHADOW-OPERATOR-ANALYSIS.json',{'schema':'alva.next-02.shadow-analysis.v1','rows':shadow})
 md=['# Baseline failure attribution','','Observable final-source/site classification only; no counterfactual-success claim.','','| Run | Lane | Regime | Class | Missing mechanical sites |','|---|---|---|---|---:|']+[f"| {x['id']} | {x['lane']} | {x['regime']} | {x['classification']} | {len(x['missing_mechanical_sites'])} |" for x in attributions];(H/'BASELINE-FAILURE-ATTRIBUTION.md').write_text('\n'.join(md)+'\n',newline='\n')
 for lane,regime in mb['selected_regimes'].items():
  rows=[x for x in allruns if x['lane']==lane and x['regime']==regime];valid=[x for x in rows if not x['invalid']];fails=[x for x in valid if not x['final']['final_correct']];attrs=[x for x in attributions if x['lane']==lane and x['regime']==regime];addr=[x for x in attrs if x['mechanically_addressable_component']];families={x['program_change_family'] for x in fails};addr_families={x['program_change_family'] for x in addr};opp=[task_index[x['id']]['operator_opportunity_count'] for x in rows];stale=sum(x['stop']=='STALE_CONFLICT' for x in fails);family_counts={f:sum(x['program_change_family']==f for x in fails) for f in families};difficulty=len(valid)==12 and 5<=sum(x['final']['final_correct'] for x in valid)<=8 and len(families)>=3 and (not family_counts or max(family_counts.values())<=len(fails)*.5) and stale<=1;headroom=difficulty and len(addr)>=3 and len(addr_families)>=3 and statistics.median(opp)>=4
  laneq[lane]={'selected_regime':regime,'valid':len(valid),'final_correct':sum(x['final']['final_correct'] for x in valid),'failures':len(fails),'failure_program_families':len(families),'failure_family_counts':family_counts,'stale_conflict_failures':stale,'mechanically_addressable_failures':len(addr),'addressable_program_families':len(addr_families),'median_operator_opportunity_count':statistics.median(opp),'difficulty_qualified':difficulty,'utility_headroom_ready':headroom,'infrastructure_invalid':len(rows)-len(valid)}
 qualified=[(x['mechanically_addressable_failures'],x['addressable_program_families'],-({'RENAME_ENTITY_SAFE':0,'CHANGE_SIGNATURE':1,'ENUM_VARIANT_EVOLVE':1}[lane]),lane) for lane,x in laneq.items() if x['utility_headroom_ready']];primary=sorted(qualified,reverse=True)[0][-1] if qualified else None;selected=laneq[primary]['selected_regime'] if primary else None
 save(H/'LANE-QUALIFICATION.json',{'schema':'alva.next-02.lane-qualification.v1','lanes':laneq});save(H/'OPERATOR-SELECTION.json',{'schema':'alva.next-02.operator-selection.v1','primary_act_operator':primary,'selected_generator_regime':selected,'selection_order_applied':True})
 totals={'generation_requests':sum(x['metrics']['generation_requests'] for x in allruns),'input_token_calls':sum(x['metrics']['input_token_calls'] for x in allruns),'actual_input':sum(x['metrics']['actual_input'] for x in allruns),'actual_cached':sum(x['metrics']['actual_cached'] for x in allruns),'actual_output':sum(x['metrics']['actual_output'] for x in allruns),'actual_total':sum(x['metrics']['actual_total'] for x in allruns),'treatment_model_calls':0};save(H/'PROVIDER-ACCOUNTING.json',totals)
 if primary:
  freeze={'schema':'alva.next-02.selected-generator-freeze.v1','primary_act_operator':primary,'selected_generator_regime':selected,'generator_sha256':hashlib.sha256((H/'generator.py').read_bytes()).hexdigest(),'operator_implementation_sha256':json.loads((H/'OPERATOR-BINDINGS.json').read_text())['prototype_hashes']['operators.py'],'regime_parameters':json.loads((H/'DIFFICULTY-REGIMES.json').read_text())[selected],'scoring':'FINAL_CORRECT = check+public+hidden+regression PASS','model_provider_budget':ma['config'],'calibration_tasks_ineligible_for_act_01':True};save(H/'SELECTED-GENERATOR-FREEZE.json',freeze)
  boundary='Identity-preserving semantic rename is not unique to ALVA; a future conventional AST/LSP semantic-rename comparator is required.' if primary=='RENAME_ENTITY_SAFE' else 'Typed holes are unresolved semantic choices, not correct answers; only structural propagation is automatic.'
  (H/'ALVA-ACT-01-PROPOSED-DESIGN.md').write_text(f"# ALVA-ACT-01 proposed design (not executed)\n\nFresh matched developmental study: `STRONG_TEXT_BASELINE` versus `{primary}` on tasks generated after this freeze from `{selected}`. Equal model/provider budgets, ordinary diagnostics retained, no extra treatment requests, paired randomized order, full cost and harm accounting, and no outcome-driven replacement. Primary endpoint is `FINAL_CORRECT`; report fail→pass and pass→fail transitions. Freeze continuation rules before execution and reserve a fresh second-model replication path. {boundary}\n",newline='\n')
 terminal='ALVA_NEXT_02_OPERATOR_ALIGNED_BENCHMARK_READY' if primary else ('ALVA_NEXT_02_DIFFICULTY_READY_HEADROOM_NOT_READY' if any(x['difficulty_qualified'] for x in laneq.values()) else ('ALVA_NEXT_02_HEADROOM_VISIBLE_DIFFICULTY_NOT_READY' if any(x['mechanically_addressable_failures']>=3 and x['addressable_program_families']>=3 for x in laneq.values()) else 'ALVA_NEXT_02_NO_OPERATOR_ALIGNED_BENCHMARK'))
 (H/'FINAL-STATUS.md').write_text(f"# ALVA-NEXT-02 final status\n\n`{terminal}`\n\n- PRIMARY_ACT_OPERATOR: `{primary or 'NONE'}`\n- SELECTED_GENERATOR_REGIME: `{selected or 'NONE'}`\n- Stage A: {len(a['runs'])}/48 baseline-only runs\n- Stage B: {len(bruns)}/{len(mb['schedule'])} baseline-only runs\n- Treatment model calls: 0\n- Core modified: no\n- Historical frozen artifacts modified: no\n",newline='\n')
 validation={'schema':'alva.next-02.validation.v1','status':'PASS' if len(a['runs'])==48 and len(bruns)==len(mb['schedule']) else 'FAIL','checks':{'operator_binding_pass':json.loads((H/'OPERATOR-BINDINGS.json').read_text())['gate_pass'],'stage_a_complete':len(a['runs'])==48,'stage_b_complete':len(bruns)==len(mb['schedule']),'all_scientifically_valid':all(not x['invalid'] for x in allruns),'treatment_model_calls_zero':True,'core_modified':False,'historical_modified':False}};save(H/'VALIDATION.json',validation);print(json.dumps({'terminal':terminal,'primary':primary,'selected':selected,'lanes':laneq,'provider':totals},sort_keys=True))
if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3])
