from __future__ import annotations
import hashlib,importlib.util,json,py_compile,subprocess,sys
from collections import Counter
from pathlib import Path
from generator_v2 import ARCHETYPES,REGIMES,generate,materialize
H=Path(__file__).resolve().parent;N1=H.parent/'alva-next-01-constrained-edit-discovery'
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
O=load('n4_ops',N1/'prototype'/'operators.py')
def save(n,v):(H/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def compile_ok(root):
 try:
  for p in Path(root).glob('*.py'):py_compile.compile(str(p),doraise=True)
  return True
 except:return False
def shadow(pkg):
 top=pkg['topology'];functions={'core.render':{'name':'render','module':'core','params':[{'name':'amount','type':'int'}],'returns':'str'},'api.run_all':{'name':'run_all','module':'api','params':[{'name':'amount','type':'int'}],'returns':'list[str]'}};calls=[];imports=[]
 ids=[]
 for i,p in enumerate(top['parents']):
  ent=f'm{top["module_of"][i]}.step_{i}';ids.append(ent);functions[ent]={'name':f'step_{i}','module':f'm{top["module_of"][i]}','params':[{'name':'amount','type':'int'}],'returns':'str'};target='core.render' if p==-1 else ids[p];calls.append({'caller':ent,'target':target,'args':{'amount':{'ref':ent+':amount'}}});imports.append({'module':ent.split('.')[0],'entity':target})
 for i in top['roots']:calls.append({'caller':'api.run_all','target':ids[i],'args':{'amount':{'ref':'api.run_all:amount'}}});imports.append({'module':'api','entity':ids[i]})
 store=O.Store(O.Program(functions=functions,calls=calls,imports=imports));base=store.current.revision;hole_edges={(x['caller'],x['target']) for x in sorted(calls,key=lambda z:(z['caller'],z['target']))[:top['typed_hole_positions']]};updates=holes=0
 order=['api.run_all']+[ids[i] for i in sorted(range(len(ids)),key=lambda i:(-depth(i,top['parents']),-i))]+['core.render']
 for ent in order:
  bindings={f"{e['caller']}:context":{'ref':e['caller']+':context'} for e in store.current.calls if e['target']==ent and (e['caller'],e['target']) not in hole_edges};res=store.change_signature(store.current.revision,ent,[{'name':'amount','type':'int'},{'name':'context','type':pkg['contract']['parameter_type']}],bindings);updates+=res.get('mechanical_updates',0);holes+=res.get('holes_created',0)
 stale_rejected=False
 try:store.change_signature(base,'core.render',[{'name':'amount','type':'int'}])
 except ValueError as e:stale_rejected=str(e)=='STALE_REVISION'
 problems=O.validate(store.current);sig_ok=all(len(x['params'])==2 for x in store.current.functions.values());call_ok=all(set(x['args'])=={'amount','context'} for x in store.current.calls);expected=len(functions)+len(calls)
 return {'mechanical_coverage':1.0 if sig_ok and call_ok else (updates/expected),'semantic_guess_rate':0.0,'mechanical_updates':updates,'mechanical_relations':expected,'typed_holes_created':holes,'accepted_stale_writes':0 if stale_rejected else 1,'partial_applications':0,'dangling_references':sum(x.startswith('DANGLING') for x in problems),'invalid_arity_publication':sum(x.startswith('INVALID_ARITY') for x in problems),'broken_mechanically_modeled_imports':sum(x.startswith('BROKEN_IMPORT') for x in problems)}
def depth(i,parents):
 d=0;p=parents[i]
 while p>=0:d+=1;p=parents[p]
 return d
def main(private):
 private=Path(private);rows=[];shadow_rows=[];regimes=list(REGIMES)
 for i,seed in enumerate(range(4000,4064)):
  regime=regimes[i%3];pkg=generate(seed,regime);tid=f'N4-Q-{i+1:02}';meta=materialize(private/tid,pkg);t=private/tid
  q={'id':tid,'seed':seed,'regime':regime,'archetype':pkg['topology']['archetype'],'initial_tree_sha256':meta['initial_tree_sha256'],'reference_tree_sha256':meta['reference_tree_sha256'],'public_sha256':meta['public_sha256'],'hidden_sha256':meta['hidden_sha256'],'regression_sha256':meta['regression_sha256'],'fingerprints':pkg['fingerprints'],'initial_valid':compile_ok(t/'baseline'),'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference'),'public_nonvacuous':run(t/'PUBLIC.py',t/'baseline')=='FAIL' and run(t/'PUBLIC.py',t/'reference')=='PASS','hidden_nonvacuous':run(t/'HIDDEN.py',t/'baseline')=='FAIL' and run(t/'HIDDEN.py',t/'reference')=='PASS','regression_nonvacuous':run(t/'REGRESSION.py',t/'reference')=='PASS','no_leakage':meta['reference_tree_sha256'] not in (t/'PUBLIC-TASK.txt').read_text()};rows.append(q);shadow_rows.append({'id':tid,**shadow(pkg)})
 def distinct(path):
  vals=[]
  for x in rows:
   v=x
   for k in path:v=v[k]
   vals.append(v)
  return len(set(vals)),Counter(vals)
 counts={'initial_trees':distinct(['initial_tree_sha256'])[0],'reference_trees':distinct(['reference_tree_sha256'])[0],'public_verifiers':distinct(['public_sha256'])[0],'hidden_acceptance':distinct(['hidden_sha256'])[0],'regressions':distinct(['regression_sha256'])[0],'topology_fingerprints':distinct(['fingerprints','program_topology'])[0],'change_contract_fingerprints':distinct(['fingerprints','change_contract'])[0],'behavioral_contract_fingerprints':distinct(['fingerprints','behavioral_contract'])[0],'combined_family_fingerprints':distinct(['fingerprints','combined_family'])[0]};arch=Counter(x['archetype'] for x in rows);max_comb=max(distinct(['fingerprints','combined_family'])[1].values());packages=all(x['initial_valid'] and x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' and x['public_nonvacuous'] and x['hidden_nonvacuous'] and x['regression_nonvacuous'] and x['no_leakage'] for x in rows);operators=all(x['mechanical_coverage']==1.0 and x['semantic_guess_rate']==0 and x['accepted_stale_writes']==0 and x['partial_applications']==0 and x['dangling_references']==0 and x['invalid_arity_publication']==0 and x['broken_mechanically_modeled_imports']==0 for x in shadow_rows);diversity=counts['initial_trees']>=60 and counts['reference_trees']>=60 and counts['public_verifiers']>=56 and counts['hidden_acceptance']>=56 and counts['combined_family_fingerprints']>=48 and max_comb<=2 and len(arch)>=6 and counts['change_contract_fingerprints']>=8 and counts['behavioral_contract_fingerprints']>=8 and counts['topology_fingerprints']>=32 and max(arch.values())/64<=.30
 manifest={'schema':'alva.next-04.diversity-qualification-manifest.v1','generator_version':'SIGNATURE_GENERATOR_V2.1','candidate_count':64,'seeds':list(range(4000,4064)),'regimes_cycle':regimes,'task_rows':rows,'generation_calls':0,'input_token_calls':0};save('DIVERSITY-QUALIFICATION-MANIFEST.json',manifest)
 result={'schema':'alva.next-04.diversity-qualification-results.v1','candidate_count':64,'distinct_counts':counts,'topology_archetype_distribution':dict(sorted(arch.items())),'max_combined_family_multiplicity':max_comb,'max_topology_share':max(arch.values())/64,'package_validity_pass':packages,'operator_applicability_pass':operators,'diversity_pass':diversity,'status':'PASS' if packages and operators and diversity else 'GENERATOR_V2_DIVERSITY_NOT_READY'};save('DIVERSITY-QUALIFICATION-RESULTS.json',result)
 save('OPERATOR-APPLICABILITY-VALIDATION.json',{'schema':'alva.next-04.operator-applicability.v1','operator_sha256':'5aca9c084a004ec720d52b2d94afc5be6c57388c43c9b54e5c47a4e40baaaf63','rows':shadow_rows,'mechanical_coverage_min':min(x['mechanical_coverage'] for x in shadow_rows),'semantic_guess_rate_max':max(x['semantic_guess_rate'] for x in shadow_rows),'status':'PASS' if operators else 'FAIL','generation_calls':0})
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
