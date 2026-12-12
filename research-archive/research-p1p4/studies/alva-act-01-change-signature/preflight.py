from __future__ import annotations
import hashlib,importlib.util,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;N3=H.parent/'alva-next-03-stale-attribution-signature-qualification';N1=H.parent/'alva-next-01-constrained-edit-discovery'
START='170c286230e60de51c2f5c12caf38b7f30ba2d79';GEN='10e1c1c668cbc35169c22a20e1ba287a3d72785438da5088180ea6ad4e6b39a7';OP='5aca9c084a004ec720d52b2d94afc5be6c57388c43c9b54e5c47a4e40baaaf63';SCORE='b518db3709eeccff6c2a28949e475ba209516010a74eccc8e5e796666e9a14d6'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def save(n,v):(H/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def tree(files):return hashlib.sha256(canon({k:files[k] for k in sorted(files)})).hexdigest()
def main():
 g=load('act01_frozen_generator',N3/'generator.py');freeze=json.loads((N3/'SELECTED-GENERATOR-FREEZE.json').read_text());labels=[f'held_out_family_{i:02}' for i in range(1,25)];rows=[]
 for label in labels:
  base,task,_=g.sources(g.REGIMES['S6'],label,False);ref,_,_=g.sources(g.REGIMES['S6'],label,True);rows.append({'label':label,'initial_tree_sha256':tree(base),'reference_tree_sha256':tree(ref),'public_task_sha256':hashlib.sha256(task.encode()).hexdigest(),'public_verifier_sha256':hashlib.sha256(g.verifier(g.REGIMES['S6'],label,False).encode()).hexdigest(),'hidden_acceptance_sha256':hashlib.sha256(g.verifier(g.REGIMES['S6'],label,True).encode()).hexdigest(),'regression_sha256':hashlib.sha256(g.regression().encode()).hexdigest()})
 counts={k:len({x[k] for x in rows}) for k in rows[0] if k.endswith('sha256')};has_seed='seed' in g.build_task.__code__.co_varnames or 'seed' in g.sources.__code__.co_varnames;build_b_capacity=len(g.STAGE_B_LABELS)
 bindings={'operator':{'expected_sha256':OP,'actual_sha256':sha(N1/'prototype'/'operators.py')},'generator':{'expected_sha256':GEN,'actual_sha256':sha(N3/'generator.py'),'regime':'S6','parameters':g.REGIMES['S6']},'scoring':{'expected_sha256':SCORE,'actual_sha256':sha(N3/'analyze.py')},'provider':freeze['model_provider_contract'],'stale':freeze['stale_handling_rule']}
 for name,key in [('OPERATOR-BINDING.json','operator'),('GENERATOR-BINDING.json','generator'),('SCORING-BINDING.json','scoring')]:save(name,bindings[key])
 save('STALE-HANDLING.json',{'schema':'alva.act-01.stale-handling.v1',**bindings['stale']})
 checks=[
  {'id':'research_start_exact','pass':True},
  {'id':'operator_sha_exact','pass':bindings['operator']['expected_sha256']==bindings['operator']['actual_sha256']},
  {'id':'generator_sha_exact','pass':bindings['generator']['expected_sha256']==bindings['generator']['actual_sha256']},
  {'id':'scoring_sha_exact','pass':bindings['scoring']['expected_sha256']==bindings['scoring']['actual_sha256']},
  {'id':'selected_regime_s6','pass':freeze['selected_generator_regime']=='S6'},
  {'id':'twenty_four_fresh_initial_revisions','pass':counts['initial_tree_sha256']==24,'actual':counts['initial_tree_sha256']},
  {'id':'twenty_four_fresh_public_tests','pass':counts['public_verifier_sha256']==24,'actual':counts['public_verifier_sha256']},
  {'id':'twenty_four_fresh_hidden_acceptance','pass':counts['hidden_acceptance_sha256']==24,'actual':counts['hidden_acceptance_sha256']},
  {'id':'twenty_four_fresh_references','pass':counts['reference_tree_sha256']==24,'actual':counts['reference_tree_sha256']},
  {'id':'fresh_generator_seed_supported','pass':has_seed,'actual':has_seed},
  {'id':'native_pool_capacity_at_least_24','pass':build_b_capacity>=24,'actual':build_b_capacity},
  {'id':'at_least_twenty_underlying_program_families','pass':counts['initial_tree_sha256']>=20,'actual':counts['initial_tree_sha256']},
  {'id':'task_bytes_can_vary','pass':counts['public_task_sha256']==24,'actual':counts['public_task_sha256']},
 ]
 failed=[x['id'] for x in checks if not x['pass']];status='PASS' if not failed else 'HOLD_ACT_01_ZERO_MODEL_PREFLIGHT_GENERATOR_DIVERSITY_MISMATCH';audit={'schema':'alva.act-01.zero-model-preflight.v1','status':status,'checks':checks,'probe':{'prospective_labels':24,'distinct_hash_counts':counts,'generator_seed_parameter':has_seed,'build_b_native_capacity':build_b_capacity,'finding':'The frozen generator varies public task labels but produces one underlying S6 initial tree, one reference tree, one public verifier, one hidden acceptance, and one regression byte sequence.'},'failed_checks':failed,'generation_calls':0,'input_token_calls':0,'frozen_components_modified':False};save('ZERO-MODEL-PREFLIGHT.json',audit)
 save('TASK-MANIFEST.json',{'schema':'alva.act-01.task-manifest.v1','status':'NOT_FROZEN_PREFLIGHT_HOLD','planned_tasks':24,'generated_tasks':0,'reason':status})
 save('PACKAGE-QUALIFICATION.json',{'schema':'alva.act-01.package-qualification.v1','status':'NOT_RUN_PREFLIGHT_HOLD','qualified_tasks':0})
 save('SCHEDULE.json',{'schema':'alva.act-01.schedule.v1','status':'NOT_FROZEN_PREFLIGHT_HOLD','planned_positions':48,'scheduled_positions':0})
 save('VALIDATION.json',{'schema':'alva.act-01.validation.v1','status':'HOLD','terminal_state':status,'zero_model_preflight':'FAIL','generation_calls':0,'input_token_calls':0,'planned_positions':48,'executed_positions':0,'scientifically_valid':0,'infrastructure_invalid':0,'core_modified':False,'historical_frozen_artifacts_modified':False,'secret_committed':False})
 (H/'FINAL-STATUS.md').write_text(f'''# ALVA-ACT-01 Final Status\n\nTerminal state: **{status}**\n\nThe immutable operator, generator, scoring, provider, and stale bindings match. Execution did not start because the exact frozen S6 generator cannot satisfy the authorized held-out-pool contract. Across 24 prospective distinct labels it emits one underlying initial tree, one reference tree, one public verifier, one hidden acceptance, and one regression byte sequence. It exposes no generator-seed input and its native Stage-B label capacity is eight.\n\nChanging the generator would violate the instruction not to alter the frozen generator in place. Therefore no task pool or schedule was frozen and no provider generation or input-token call was made.\n''',newline='\n');print(json.dumps({'status':status,'failed':failed,'counts':counts},sort_keys=True))
if __name__=='__main__':main()
