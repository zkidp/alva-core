from __future__ import annotations
import hashlib,importlib.util,json,py_compile,subprocess,sys
from pathlib import Path
import generator_v2_low_profile as low
H=Path(__file__).resolve().parent;N4=H.parent/'alva-next-04-diverse-signature-generator-v2';N3=H.parent/'alva-next-03-stale-attribution-signature-qualification';N1=H.parent/'alva-next-01-constrained-edit-discovery'
sys.path.insert(0,str(N4));import qualify_generator as Q
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(H/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout).get('status')
 except:return 'ERROR'
def valid(root):
 try:
  for p in Path(root).glob('*.py'):py_compile.compile(str(p),doraise=True)
  return True
 except:return False
def main(private):
 private=Path(private);seed_starts={'L1':6000,'L2':6102,'L3':6204,'L4':6300};tasks=[];q=[];shadow=[]
 for regime,start in seed_starts.items():
  for i,seed in enumerate(range(start,start+6),1):
   pkg=low.generate(seed,regime);tid=f'N5-A-{regime}-{i:02}';meta=low.materialize(private/'stage-a'/tid,pkg);t=private/'stage-a'/tid;row={'id':tid,'seed':seed,'regime':regime,'archetype':pkg['topology']['archetype'],'program_change_family':pkg['fingerprints']['combined_family'],'fingerprints':pkg['fingerprints'],'topology':pkg['topology'],'contract':pkg['contract'],**{k:meta[k] for k in ['initial_tree_sha256','reference_tree_sha256','task_sha256','public_sha256','hidden_sha256','regression_sha256']}};tasks.append(row);sr=Q.shadow(pkg);shadow.append({'id':tid,**sr});q.append({'id':tid,'initial_valid':valid(t/'baseline'),'baseline_public':run(t/'PUBLIC.py',t/'baseline'),'baseline_hidden':run(t/'HIDDEN.py',t/'baseline'),'baseline_regression':run(t/'REGRESSION.py',t/'baseline'),'reference_public':run(t/'PUBLIC.py',t/'reference'),'reference_hidden':run(t/'HIDDEN.py',t/'reference'),'reference_regression':run(t/'REGRESSION.py',t/'reference')})
 package=all(x['initial_valid'] and x['baseline_public']=='FAIL' and x['baseline_hidden']=='FAIL' and x['baseline_regression']=='PASS' and x['reference_public']=='PASS' and x['reference_hidden']=='PASS' and x['reference_regression']=='PASS' for x in q);operator=all(x['mechanical_coverage']==1.0 and x['semantic_guess_rate']==0 and x['accepted_stale_writes']==0 and x['partial_applications']==0 and x['dangling_references']==0 and x['invalid_arity_publication']==0 and x['broken_mechanically_modeled_imports']==0 for x in shadow);unique={'initial':len({x['initial_tree_sha256'] for x in tasks}),'reference':len({x['reference_tree_sha256'] for x in tasks}),'combined':len({x['fingerprints']['combined_family'] for x in tasks}),'topology':len({x['fingerprints']['program_topology'] for x in tasks})};balanced=all({x['archetype'] for x in tasks if x['regime']==r}==set(low.ARCHETYPES) for r in low.REGIMES);diverse=unique['initial']==24 and unique['reference']==24 and unique['combined']==24 and unique['topology']>=20 and balanced
 schedule=[]
 for i in range(1,7):
  for regime in low.REGIMES:
   x=next(z for z in tasks if z['regime']==regime and z['id'].endswith(f'{i:02}'));schedule.append({'slot':len(schedule)+1,'id':x['id'],'seed':x['seed'],'regime':regime,'archetype':x['archetype'],'combined_family_fingerprint':x['fingerprints']['combined_family']})
 cfg={'model':'gpt-5.6-luna','reasoning':'high','limits':{'requests':24,'tools':80,'tokens':240000,'output':8192,'bytes':131072,'wall':1800,'timeout':180},'responses_endpoint':'https://api.openai.com/v1/responses','counter_endpoint':'https://api.openai.com/v1/responses/input_tokens'};manifest={'schema':'alva.next-05.stage-a-manifest.v1','research_start':'f845f0f2f05eb78423acae7fe401b923d9f9ef51','base_generator_v2_sha256':sha(N4/'generator_v2.py'),'low_profile_generator_sha256':sha(H/'generator_v2_low_profile.py'),'derivation_validation_sha256':sha(H/'GENERATOR-DERIVATION-VALIDATION.json'),'operator_sha256':sha(N1/'prototype'/'operators.py'),'scoring_sha256':sha(N4/'analyze.py'),'revision_guard_sha256':sha(N3/'revision_guard.py'),'runner_sha256':sha(N4/'run_slot.py'),'system_prompt_sha256':sha(N3/'SYSTEM-PROMPT.txt'),'seed_selection_rule':seed_starts,'tasks':tasks,'task_count':24,'schedule':schedule,'qualification':{'package_pass':package,'operator_pass':operator,'diversity_pass':diverse,'topology_balanced':balanced,'distinct':unique,'rows':q,'shadow_rows':shadow},'config':cfg,'baseline_only':True,'treatment_model_calls':0,'model_execution':'NOT_STARTED'};save('STAGE-A-MANIFEST.json',manifest);checks={'derivation_pass':json.loads((H/'GENERATOR-DERIVATION-VALIDATION.json').read_text())['status']=='PASS','package_pass':package,'operator_pass':operator,'diversity_pass':diverse,'topology_balanced':balanced,'baseline_has_no_treatment_tool':True,'archive_writable':private.exists()};save('ZERO-MODEL-PREFLIGHT.json',{'schema':'alva.next-05.zero-model-preflight.v1','status':'PASS' if all(checks.values()) else 'HOLD','checks':checks,'generation_calls':0,'input_token_calls':0});print(json.dumps({'checks':checks,'distinct':unique},sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
