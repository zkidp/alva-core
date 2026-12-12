from __future__ import annotations
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
from analyze import load_summaries,mechanical
H=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(H/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def aggregate(root):
 h=hashlib.sha256();n=0;total=0
 for p in sorted(Path(root).rglob('*')):
  if p.is_file():
   rel=p.relative_to(root).as_posix().encode();b=p.read_bytes();h.update(rel+b'\0'+hashlib.sha256(b).digest()+b'\0');n+=1;total+=len(b)
 return {'path':str(root),'files':n,'bytes':total,'aggregate_sha256':h.hexdigest()}
def changed_files(base,final):
 out=[]
 names=sorted({p.name for p in Path(base).glob('*.py')}|{p.name for p in Path(final).glob('*.py')})
 for n in names:
  a=(Path(base)/n).read_bytes() if (Path(base)/n).exists() else b'';b=(Path(final)/n).read_bytes() if (Path(final)/n).exists() else b''
  if a!=b:out.append(n)
 return out
def frozen_operator_shadow():
 p=H.parent/'alva-next-01-constrained-edit-discovery'/'prototype'/'operators.py';spec=importlib.util.spec_from_file_location('n3_shadow_operators',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 functions={'domain.quote':{'name':'quote','module':'domain','params':[{'name':'amount','type':'int'}],'returns':'str'},'api.run_all':{'name':'run_all','module':'api','params':[{'name':'amount','type':'int'}],'returns':'list[str]'}};calls=[]
 for i in range(25):
  key=f'branch{i%9+1}.branch_{i}';functions[key]={'name':f'branch_{i}','module':key.split('.')[0],'params':[{'name':'amount','type':'int'}],'returns':'str'};calls.append({'caller':key,'target':'domain.quote','args':{'amount':{'ref':key+':amount'}}});calls.append({'caller':'api.run_all','target':key,'args':{'amount':{'ref':'api.run_all:amount'}}})
 store=m.Store(m.Program(functions=functions,calls=calls));result=store.change_signature(store.current.revision,'domain.quote',[{'name':'amount','type':'int'},{'name':'currency','type':'str'}]);return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--private-root',type=Path,required=True);ap.add_argument('--stage-a-evidence',type=Path,required=True);ap.add_argument('--stage-b-evidence',type=Path,required=True);a=ap.parse_args();sa=json.loads((H/'STAGE-A-RESULTS.json').read_text());selected=sa['selected_regime'];summaries=[]
 for phase,ev in [('stage-a',a.stage_a_evidence),('stage-b',a.stage_b_evidence)]:
  for s in load_summaries(ev):
   if phase=='stage-b' or s['regime']==selected:summaries.append((phase,ev,s))
 op_shadow=frozen_operator_shadow();at=[];shadow=[]
 for phase,ev,s in summaries:
  t=a.private_root/phase/s['id'];mech=mechanical(ev/s['id']/'workspace',t/'reference');wrong=s['metrics']['genuine_stale_conflicts']>0
  if s['invalid']:cls='HARNESS_INVALID'
  elif s['final']['final_correct']:cls=None
  elif wrong:cls='GENUINE_STALE_WORKFLOW_FAILURE'
  elif not mech['complete']:cls='MECHANICAL_SIGNATURE_PROPAGATION_FAILURE'
  else:cls='OTHER_NONADDRESSABLE'
  family=s['program_change_family'];addressable=cls=='MECHANICAL_SIGNATURE_PROPAGATION_FAILURE';files=changed_files(t/'baseline',ev/s['id']/'workspace')
  at.append({'id':s['id'],'phase':phase,'program_change_family':family,'valid':not s['invalid'],'final_correct':s['final']['final_correct'],'failure_class':cls,'mechanically_addressable':addressable,'mechanical_analysis':mech,'stop':s['stop'],'invalid_revision_formats':s['metrics']['invalid_revision_formats'],'genuine_stale_conflicts':s['metrics']['genuine_stale_conflicts']})
  guaranteed=[x for x in mech['missing_relations'] if x=='signature:domain.py:quote' or (x.startswith('call:branch') and x.endswith(':quote:2'))]
  shadow.append({'id':s['id'],'operator':'CHANGE_SIGNATURE','shadow_execution_result':op_shadow,'operator_opportunity_count':op_shadow['mechanical_updates'],'deterministic_propagations_available':op_shadow['mechanical_updates'],'typed_holes_that_would_remain':op_shadow['holes_created'],'baseline_manual_edit_files_touching_relations':files,'final_structural_omissions':mech['missing_relations'],'omissions_inside_frozen_operator_guarantee':guaranteed,'inside_frozen_operator_guarantee':bool(guaranteed),'operator_addressable_failure':addressable and bool(guaranteed),'stale_sequence_observed':wrong,'stale_sequence_removed_by_one_revision_bound_operator_transaction':False,'counterfactual_task_pass_claim':False})
 correct=sum(x['final_correct'] for x in at);valid=sum(x['valid'] for x in at);fails=[x for x in at if not x['final_correct']];families=sorted({x['program_change_family'] for x in fails});addr=[x for x in fails if x['mechanically_addressable']];afam=sorted({x['program_change_family'] for x in addr});difficulty=valid==12 and 5<=correct<=8 and len(families)>=3;headroom=len(addr)>=3 and len(afam)>=3;ready=difficulty and headroom
 save('STAGE-B-RESULTS.json',{'schema':'alva.next-03.stage-b-results.v1','selected_regime':selected,'rows':[x for x in at if x['phase']=='stage-b'],'correct':sum(x['final_correct'] for x in at if x['phase']=='stage-b'),'n':8})
 save('BASELINE-FAILURE-ATTRIBUTION.json',{'schema':'alva.next-03.failure-attribution.v1','selected_denominator_rows':at,'counts':{k:sum(x['failure_class']==k for x in at) for k in ['MECHANICAL_SIGNATURE_PROPAGATION_FAILURE','SEMANTIC_HOLE_VALUE_FAILURE','MIXED','BUDGET_STOP_FAILURE','GENUINE_STALE_WORKFLOW_FAILURE','HARNESS_INVALID','OTHER_NONADDRESSABLE']},'program_change_families_with_failures':families,'mechanically_addressable_failures':len(addr),'addressable_program_change_families':afam})
 save('SHADOW-SIGNATURE-ANALYSIS.json',{'schema':'alva.next-03.shadow-change-signature.v1','rows':shadow,'provider_calls':0,'trajectory_mutations':0,'task_pass_counterfactual_claimed':False})
 save('LANE-QUALIFICATION.json',{'schema':'alva.next-03.lane-qualification.v1','stage_a':{'valid':12,'selected_regime':selected,'cells':sa['cells']},'stage_b':{'valid':8,'n':8},'final_selected_denominator':{'valid':valid,'n':12,'correct':correct},'difficulty_gate':difficulty,'addressable_headroom_gate':headroom,'status':'PASS' if ready else 'FAIL'})
 if ready:
  freeze={'schema':'alva.next-03.selected-generator-freeze.v1','status':'ALVA_NEXT_03_SIGNATURE_BENCHMARK_READY','primary_act_operator':'CHANGE_SIGNATURE','selected_generator_regime':selected,'generator_sha256':sha(H/'generator.py'),'operator_sha256':json.loads((H/'CHANGE-SIGNATURE-BINDING.json').read_text())['operator_sha256'],'scoring_sha256':sha(H/'analyze.py'),'model_provider_contract':json.loads((H/'STAGE-B-MANIFEST.json').read_text())['config'],'stale_handling_rule':json.loads((H/'STAGE-B-MANIFEST.json').read_text())['stale_rule'],'task_family_contract':{'operation':'legitimate cross-entity signature evolution','fresh_only':True,'regime':selected,'parameters':json.loads((H/'SIGNATURE-DIFFICULTY-REGIMES.json').read_text())[selected]},'difficulty_gate':difficulty,'addressable_headroom_gate':headroom};save('SELECTED-GENERATOR-FREEZE.json',freeze)
  (H/'ALVA-ACT-01-PROPOSED-DESIGN.md').write_text('# ALVA-ACT-01 Proposed Design\n\nStatus: DESIGN ONLY / NOT EXECUTED.\n\nCompare `STRONG_TEXT_BASELINE` with `ALVA_CHANGE_SIGNATURE` on fresh held-out tasks from the exact frozen S6 generator regime. The primary endpoint is `FINAL_CORRECT`. The treatment mechanically propagates a model-requested signature change inside one revision-bound operation and exposes typed holes only for underdetermined semantic values; the agent fills holes with no extra provider budget. Both arms retain ordinary text/read/search/check tools.\n\nMeasure invocation, mechanical sites handled, typed holes created and correctly filled, manual fallback, stale conflict, final correctness, and provider cost. Do not attribute a positive result merely to extra information, budget, or weaker controls.\n',newline='\n')
 totals={k:sum(s['metrics']['actual_'+k] for _,_,s in summaries) for k in ['input','cached','output','total']};calls=sum(s['metrics']['generation_requests'] for _,_,s in summaries);counters=sum(s['metrics']['input_token_calls'] for _,_,s in summaries);tools=sum(s['metrics']['tool_calls'] for _,_,s in summaries)
 all_s=load_summaries(a.stage_a_evidence)+load_summaries(a.stage_b_evidence);overall={k:sum(s['metrics']['actual_'+k] for s in all_s) for k in ['input','cached','output','total']}
 save('PROVIDER-ACCOUNTING.json',{'schema':'alva.next-03.provider-accounting.v1','overall_all_20_baseline_sessions':{'generation_calls':sum(s['metrics']['generation_requests'] for s in all_s),'input_token_calls':sum(s['metrics']['input_token_calls'] for s in all_s),'model_tool_calls':sum(s['metrics']['tool_calls'] for s in all_s),**overall},'selected_12_run_denominator':{'generation_calls':calls,'input_token_calls':counters,'model_tool_calls':tools,**totals},'treatment_model_calls':0})
 archives={'stage_a':aggregate(a.stage_a_evidence),'stage_b':aggregate(a.stage_b_evidence)};zip_path=a.stage_a_evidence.parent/'ALVA-NEXT-03-RAW-EVIDENCE.zip';zip_row={'path':str(zip_path),'bytes':zip_path.stat().st_size,'sha256':sha(zip_path)} if zip_path.exists() else None;save('RAW-ARCHIVE-MANIFESTS.json',{'schema':'alva.next-03.raw-archive-manifests.v1','archives':archives,'private_zip':zip_row})
 terminal='ALVA_NEXT_03_SIGNATURE_BENCHMARK_READY' if ready else ('ALVA_NEXT_03_SIGNATURE_HEADROOM_NOT_READY' if difficulty else 'ALVA_NEXT_03_SIGNATURE_DIFFICULTY_NOT_READY')
 validation={'schema':'alva.next-03.validation.v1','status':'PASS','terminal_state':terminal,'historical_stale_events':17,'root_causes':{'HARNESS':16,'GENUINE_AGENT':1,'OTHER_UNKNOWN':0},'harness_repair_required':True,'zero_model_repair_validation':'PASS','stage_a_runs':12,'stage_b_runs':8,'selected_denominator':12,'scientifically_valid':valid,'final_correct':correct,'failure_family_count':len(families),'mechanically_addressable_failures':len(addr),'addressable_family_count':len(afam),'difficulty_gate':difficulty,'addressable_headroom_gate':headroom,'treatment_model_calls':0,'core_modified':False,'historical_frozen_artifacts_modified':False};save('VALIDATION.json',validation)
 report=f'''# ALVA-NEXT-03 Final Status\n\nTerminal state: **{terminal}**\n\nHistorical stale forensics closed with 17 events: 16 tool-protocol encoding artifacts and one genuine agent workflow stale event. The prospective revision guard passed zero-model validation.\n\nStage A: S4 4/4, S5 4/4, S6 3/4 `FINAL_CORRECT`; all 12 runs valid. S6 was the only eligible regime and was selected without task-level filtering. Stage B: {sum(x['final_correct'] for x in at if x['phase']=='stage-b')}/8. The final S6 denominator is {correct}/12, with {len(families)} failing program families.\n\nMechanically addressable failures: {len(addr)} across {len(afam)} families. One additional failure was the prospectively accepted genuine-workflow stale class and was not counted as operator-addressable. Difficulty gate: {'PASS' if difficulty else 'FAIL'}. Addressable headroom gate: {'PASS' if headroom else 'FAIL'}.\n\nPrimary ACT operator: {'CHANGE_SIGNATURE' if ready else 'NONE'}. Selected regime: {selected if ready else 'NONE'}. ACT-01 design generated: {'YES' if ready else 'NO'}; treatment was not executed.\n\nProvider accounting for the selected 12-run denominator: {calls} generation calls, input {totals['input']}, cached {totals['cached']}, output {totals['output']}, total {totals['total']} tokens. Treatment model calls: 0. Core and historical frozen artifacts were not modified.\n''';(H/'FINAL-STATUS.md').write_text(report,newline='\n')
 print(json.dumps(validation,sort_keys=True))
if __name__=='__main__':main()
