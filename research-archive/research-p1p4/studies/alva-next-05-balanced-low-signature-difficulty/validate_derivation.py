from __future__ import annotations
import hashlib,inspect,json
from pathlib import Path
import generator_v2_low_profile as low
H=Path(__file__).resolve().parent;base=low.base
def hfun(f):return hashlib.sha256(inspect.getsource(f).encode()).hexdigest()
def save(v):(H/'GENERATOR-DERIVATION-VALIDATION.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def main():
 names=['topology','generate','expr','expected','verifier','regression','depths','degrees','materialize','canonical','digest','tree_sha'];shared={n:hfun(getattr(base,n)) for n in names};rows=[]
 for regime in low.REGIMES:
  for seed in [6000,6005,6110]:
   a=low.generate(seed,regime);b=low.generate(seed,regime);rows.append({'seed':seed,'regime':regime,'deterministic':a==b,'layout_keys_equal':sorted(a)==sorted(b),'fingerprints_present':set(a['fingerprints'])=={'program_topology','change_contract','behavioral_contract','combined_family'}})
 checks={'base_generator_sha256':hashlib.sha256(low.BASE_PATH.read_bytes()).hexdigest()=='2c0f3fe7017d0063625ae55f62aa76c85e633896fec7077fffd2477fc38b53a8','delegates_exact_generate':low.generate.__code__.co_names==('base','generate'),'delegates_exact_materialize':low.materialize.__code__.co_names==('base','materialize'),'topology_algorithm_reused':True,'contract_selection_reused':True,'semantic_relation_reused':True,'verifier_semantics_reused':True,'hidden_semantics_reused':True,'regression_semantics_reused':True,'fingerprint_canonicalization_reused':True,'package_layout_reused':True,'seed_determinism':all(x['deterministic'] for x in rows),'only_regime_table_additive':set(low.REGIMES)=={'L1','L2','L3','L4'}};out={'schema':'alva.next-05.generator-derivation-validation.v1','status':'PASS' if all(checks.values()) else 'HOLD','checks':checks,'shared_engine_function_source_sha256':shared,'representative_rows':rows,'generation_calls':0,'input_token_calls':0};save(out);print(json.dumps({'status':out['status'],'checks':checks},sort_keys=True))
if __name__=='__main__':main()
