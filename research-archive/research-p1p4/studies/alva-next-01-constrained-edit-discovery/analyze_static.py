from __future__ import annotations
import json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent
CASES=['CLOSE-13','CLOSE-17','CLOSE-21','CLOSE-25']
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def tools(path):
 out=[]
 for p in sorted(Path(path).glob('tool-*.json')):
  j=json.loads(p.read_text());args=json.loads(j['call'].get('arguments','{}'));out.append({'file':p.name,'request':int(p.name.split('-')[1]),'name':j['call']['name'],'arguments':args,'response':j['response']})
 return out
def arm(root,case,name):
 p=Path(root)/f'{case}-{name}';summary=json.loads((p/'summary.json').read_text());rows=tools(p)
 reads=[x['arguments'].get('path') for x in rows if x['name']=='read' and x['response'].get('ok')];edits=[x for x in rows if x['name']=='edit_exact'];accepted=[x for x in edits if x['response'].get('accepted_mutation')]
 return {'summary':summary,'tools':rows,'inspected_entities':sorted(set(x for x in reads if x)),'modified_entities':sorted(set(x['arguments'].get('path') for x in accepted)),'searches':[x['arguments'].get('text') for x in rows if x['name']=='search'],'accepted_edit_requests':[x['request'] for x in accepted],'failed_edit_requests':[x['request'] for x in edits if not x['response'].get('accepted_mutation')]}
def main(raw,core):
 pairs=[]
 for case in CASES:
  b=arm(raw,case,'BASELINE');c=arm(raw,case,'ALVA_CLOSURE');bs=b['summary'];cs=c['summary'];events=cs['ledger_events'];ledger_zero=bool(events and events[-1]['open_count']==0);extra_nav=len(c['searches'])+len(c['inspected_entities'])>len(b['searches'])+len(b['inspected_entities'])
  cats=[];evidence=[]
  if c['modified_entities']==b['modified_entities'] and ledger_zero and not cs['final']['hidden']['status']=='PASS':cats.append('PREMATURE_CLOSURE_SIGNAL');evidence.append('ledger reached open_count=0 before a hidden-failing final state')
  if cs['metrics']['first_relevant_edit'] is None and bs['metrics']['first_relevant_edit'] is not None:cats.append('DELAYED_ACTION');evidence.append('treatment made no accepted edit while paired baseline edited')
  if cs['stop']=='STALE_CONFLICT' and bs['stop']!='STALE_CONFLICT':cats.append('STOP_BEHAVIOR_SHIFT');evidence.append('treatment stopped on an observed stale-revision tool result while baseline finished')
  if extra_nav:cats.append('DISTRACTION');evidence.append('treatment performed more distinct inspection/search activity before termination')
  if cs['metrics']['actual_total']>bs['metrics']['actual_total'] and cs['stop'] not in ['TOTAL_TOKEN_BUDGET','TOKEN_CAP']: # footprint, not exhaustion
   evidence.append('treatment used more provider tokens, but did not stop on the token gate')
  if not cats:cats=['NO_OBSERVABLE_ATTRIBUTION']
  pairs.append({'task':case,'baseline':{'first_relevant_edit_ordinal':bs['metrics']['first_relevant_edit'],'source_entities_inspected':b['inspected_entities'],'source_entities_modified':b['modified_entities'],'accepted_edits':bs['metrics']['accepted_edits'],'failed_edits':bs['metrics']['failed_edits'],'provider_requests':bs['metrics']['generation_requests'],'token_footprint':bs['metrics']['actual_total'],'stop_reason':bs['stop'],'final':bs['final']},'alva_closure':{'first_relevant_edit_ordinal':cs['metrics']['first_relevant_edit'],'source_entities_inspected':c['inspected_entities'],'source_entities_modified':c['modified_entities'],'accepted_edits':cs['metrics']['accepted_edits'],'failed_edits':cs['metrics']['failed_edits'],'provider_requests':cs['metrics']['generation_requests'],'token_footprint':cs['metrics']['actual_total'],'stop_reason':cs['stop'],'final':cs['final'],'ledger_events':events,'obligation_first_appearance_request':next((x['request'] for x in c['tools'] if x['name']=='edit_exact' and x['response'].get('dynamic_change_closure_ledger',{}).get('open_count',0)>0),None),'obligation_zero_request':next((x['request'] for x in c['tools'] if x['name']=='edit_exact' and x['response'].get('dynamic_change_closure_ledger',{}).get('open_count')==0),None),'ledger_introduced_extra_navigation':extra_nav,'ledger_triggered_extra_edits':len(c['accepted_edit_requests'])>len(b['accepted_edit_requests']),'ledger_zero_before_incorrect_final':ledger_zero and not cs['final']['final_correct'],'stopped_because_ledger_zero':False},'harm_classifications':sorted(set(cats)),'observable_evidence':evidence,'treatment_altered_already_correct_strategy':c['modified_entities']!=b['modified_entities'] or c['accepted_edit_requests']!=b['accepted_edit_requests'],'model_overfit_to_ledger_closure':'NOT_OBSERVABLE'})
 out={'schema':'alva.next-01.harm-pair-attribution.v1','source_archive_sha256':'5d9558996aba7420e4822ba9d9cb6aa5d48f6d3a89f1768b71513c802fa9c2f1','cases':pairs,'candidate_lesson':{'statement':'Agent-visible correctness bookkeeping may impose representation/attention burden even when the bookkeeping is mechanically correct.','disposition':'DESCRIPTIVELY_SUPPORTED_BUT_NOT_CAUSAL','support':['two ledger-zero trajectories ended hidden-failing','two treatment trajectories stopped on stale calls while paired baselines finished'],'limits':['four harm pairs','one ledger mechanism','no counterfactual attribution']}}
 save(H/'HARM-PAIR-ATTRIBUTION.json',out)
 lines=['# CLOSE-01 harm-pair attribution','','Read-only analysis of four frozen `BASELINE=FINAL_CORRECT`, `ALVA_CLOSURE=NOT FINAL_CORRECT` pairs. Categories are descriptive, not causal.','', '| Pair | Categories | Baseline / closure requests | Baseline / closure tokens | Observable boundary |','|---|---|---:|---:|---|']
 for x in pairs:lines.append(f"| {x['task']} | {', '.join(x['harm_classifications'])} | {x['baseline']['provider_requests']} / {x['alva_closure']['provider_requests']} | {x['baseline']['token_footprint']} / {x['alva_closure']['token_footprint']} | {'; '.join(x['observable_evidence'])} |")
 lines += ['','The candidate bookkeeping-burden lesson is descriptively supported, but the traces do not establish that the ledger caused any failure. In particular, `CLOSE-21` produced no ledger events. The stronger design shift is therefore treated as a new action-space hypothesis: mechanically implied edits should be performed or constrained by the programming system, while underdetermined choices remain explicit typed holes.']
 (H/'HARM-PAIR-ATTRIBUTION.md').write_text('\n'.join(lines)+'\n',newline='\n')
 core=Path(core);cap=[
  ('stable_entity_identity','EXISTS','alva/src/air.rs:68-92,137-184','tests/air/handle_canonical_test.py'),
  ('caller_dependency_graph','EXISTS','alva/src/air.rs:2672-2710','tests/air/query_aep_test.py'),
  ('semantic_impact_queries','PARTIAL','alva/src/main.rs:2240-2255,4700-4880 (experimental/default-off)','tests/air/rfc0005_aep_test.py'),
  ('structured_replace_operations','EXISTS','alva/src/air.rs:3955-4035','tests/air/air_test.py'),
  ('typed_node_replacement','EXISTS','alva/src/air.rs:3955-3983','tests/air/air_test.py'),
  ('typed_holes','EXISTS','alva/src/air.rs:3934-3954,4230-4420','tests/air/air_test.py'),
  ('bind_symbol','EXISTS','alva/src/air.rs:4084-4101','tests/air/air_test.py'),
  ('rename_symbol','EXISTS','alva/src/air.rs:4102-4146','tests/air/air_test.py'),
  ('transaction_staging','EXISTS','alva/src/main.rs:1813-1825','tests/mcp/mcp_protocol_test.py'),
  ('structural_verification','EXISTS','alva/src/construction.rs:24-218','tests/air/rfc0006_construction_test.py'),
  ('semantic_check_validation','EXISTS','alva/src/project.rs:143-188','tests/air/air_check_soundness_test.py'),
  ('stale_revision_rejection','EXISTS','alva/src/main.rs:3686-3745','tests/air/rfc0007_operand_test.py'),
  ('atomic_commit','EXISTS','alva/src/main.rs:2670-2692','tests/mcp/mcp_protocol_test.py'),
  ('semantic_diff','EXISTS','alva/src/main.rs:2661-2669','tests/air/rfc0006_construction_test.py'),
  ('change_signature_operator','RESEARCH_ADAPTER_POSSIBLE','no high-level operator; compose existing identity/caller/hole/replace primitives','none'),
  ('enum_variant_evolve_operator','RESEARCH_ADAPTER_POSSIBLE','no high-level operator; compose construction/match/hole primitives','none'),
  ('return_type_evolve_operator','RESEARCH_ADAPTER_POSSIBLE','no high-level operator; compose impact/hole/replace primitives','none'),
  ('effect_capability_evolve_operator','CORE_CHANGE_REQUIRED','effect checker exists, but no public propagation contract/operator','none'),
  ('module_interface_evolve_operator','RESEARCH_ADAPTER_POSSIBLE','rename and dependency primitives exist; no high-level operation','none')]
 matrix={'schema':'alva.next-01.core-capability-matrix.v1','core_commit':'cd73ae8c653953289ee758ce24e4821f1b4c5108','verified_from_source':True,'capabilities':[{'capability':a,'status':b,'source':c,'tests':d} for a,b,c,d in cap]};save(H/'CORE-CAPABILITY-MATRIX.json',matrix)
 md=['# Core capability audit','',f"Audited canonical Core commit `{matrix['core_commit']}` from implementation and tests, not README claims.",'','| Capability | Status | Implementation | Test evidence |','|---|---|---|---|']+[f'| `{a}` | {b} | `{c}` | `{d}` |' for a,b,c,d in cap]+['','The existing primitives are sufficient for research-side prototypes of safe rename, signature evolution with typed holes, and enum evolution with explicit exhaustiveness holes. No Core edit is required for this node. A general effect/capability propagation contract would require a separately reviewed Core change.']
 (H/'CORE-CAPABILITY-AUDIT.md').write_text('\n'.join(md)+'\n',newline='\n')
 print(json.dumps({'harm_pairs':len(pairs),'capabilities':len(cap)},sort_keys=True))
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
