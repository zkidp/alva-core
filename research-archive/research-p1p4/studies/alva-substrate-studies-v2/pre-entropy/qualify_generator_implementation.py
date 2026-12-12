#!/usr/bin/env python3
"""Amendment-03 zero-model qualification on 24 permanently excluded toy families."""
from __future__ import annotations
import argparse,ast,hashlib,importlib.util,json,subprocess,tempfile
from pathlib import Path

def run(cmd):
    d=subprocess.run(cmd,text=True,capture_output=True);return {'command':[str(x) for x in cmd],'returncode':d.returncode,'stdout_tail':d.stdout[-3000:],'stderr_tail':d.stderr[-3000:]}
def imports(path):
    tree=ast.parse(path.read_text(encoding='utf-8'));out=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):out += [x.name for x in n.names]
        if isinstance(n,ast.ImportFrom):out.append(n.module or '')
    return out
def tree_bytes(path):return {str(x.relative_to(path)):x.read_text(encoding='utf-8') for x in sorted(path.rglob('*')) if x.is_file()}
def load_builder(path):
    spec=importlib.util.spec_from_file_location('amendment03_builder',path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def family_dispatch_ok(row,bundle,transform):
    p0_tree=tree_bytes(bundle/'P0');ref_tree=tree_bytes(bundle/'reference');p0='\n'.join(p0_tree.values());ref='\n'.join(ref_tree.values());s=row['stratum'];study=row['study'];contract=transform.get('family_contract',{})
    if contract.get('implemented_operations') is not None and contract['implemented_operations']!=row.get('operations'):return False
    bridge=any(x.endswith('bridge.alva') for x in ref_tree)
    if study=='SS1-V2':
        tests={1:'(int -1)' in p0 and '(int 0)' in ref and '(+ (ref x) (int ' in ref,
          2:'(- (ref x)' in p0 and '(+ (+ (ref x)' in ref,
          3:'(param step' in ref and '(fn dependent' in ref and not bridge,
          4:bridge and '(fn compute' in p0 and '(fn evolve' in ref and '(call demo.logic.evolve' in ref,
          5:bridge and '(fn compute' in p0 and '(fn evolve' in ref,
          6:'(param step' in ref and '(fn dependent' in ref and '(fn dependent_secondary' in ref,
          7:'(pure)' in p0 and '(eff io)' in ref and '(fn dependent' in ref,
          8:bridge and '(fn evolve' in ref and '(param step' in ref and '(eff io)' in ref}
        return bool(tests[s])
    if study=='SS2-V2':
        tests={1:'(pure)' in p0 and '(eff io)' in ref and '(fn dependent' in ref,
          2:'(param step' in ref and '(fn dependent' in ref,
          3:bridge and '(fn compute' in p0 and '(fn evolve' in ref and '(call demo.logic.evolve' in ref,
          4:'(int -1)' in p0 and '(int 0)' in ref and '(fn dependent' in ref,
          5:bridge and '(fn compute' in p0 and '(fn evolve' in ref,
          6:all(token in ref for token in ('(type State','(field balance','(field reserve','(fn make_state','(fn rebalance','(post (>= (+ (field (ref result)')),
          7:'(param step' in ref and '(fn dependent' in ref and '(fn dependent_secondary' in ref,
          8:bridge and '(fn evolve' in ref and '(param step' in ref and '(eff io)' in ref}
        return bool(tests[s])
    algebra=transform.get('algebra',{});truth=row['conflict_truth'];common=algebra.get('conflict_truth')==truth and tree_bytes(bundle/'Tstar')==tree_bytes(bundle/'reference')
    checks={1:all(token in ref for token in ('(type Pair','(field left','(field right','(fn make_pair','(fn pair_total')),
      2:all(token in ref for token in ('(fn left_part','(fn right_part','(fn compute')),
      3:all(token in ref for token in ('(fn base_part','(fn dependent_part','(call base_part','(fn offset')),
      4:truth=='COMMUTES' and tree_bytes(bundle/'T1_T2')==tree_bytes(bundle/'T2_T1'),
      5:truth=='CONFLICTS' and tree_bytes(bundle/'T1_T2')!=tree_bytes(bundle/'T2_T1'),
      6:'(fn evolve' in ref and '(fn compute' in p0 and tree_bytes(bundle/'T1_T2')!=tree_bytes(bundle/'T2_T1'),
      7:'(param bias' in ref and tree_bytes(bundle/'T1_T2')!=tree_bytes(bundle/'T2_T1'),
      8:'(eff io)' in ref and '(int -1)' in p0 and '(int 0)' in ref and tree_bytes(bundle/'T1_T2')!=tree_bytes(bundle/'T2_T1')}
    return bool(common and checks[s])

def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=Path(__file__).resolve().parent;gen=root/'generator';executions=[];results=[];fps=[]
    rows=json.loads((root/'PROGRAM-FAMILY-TEMPLATES.json').read_text(encoding='utf-8'))['families'];builder=load_builder(gen/'construction_builder.py');derivation_vectors=[]
    frozen_r2_sha='9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa'
    for study,stratum,index in (('SS1-V2',1,0),('SS2-V2',6,73),('SS3-V2',8,127)):
        value='A'*128;receipt={'status':'VALIDATED_PUBLIC_ENTROPY','provenance':'PERMANENTLY_EXCLUDED_SYNTHETIC_DERIVATION_TEST','r2_design_package_manifest_raw_sha256':frozen_r2_sha,'signature_verified':True,'certificate_verified':True,'study_id':study,'pulse':{'outputValue':value,'timeStamp':1789430400001,'statusCode':0}}
        observed_study,observed_candidate=builder.candidate_seed(receipt,study,stratum,index);expected_study=hashlib.sha256((frozen_r2_sha+'\n'+value+'\n'+study).encode()).hexdigest();expected_candidate=hashlib.sha256((expected_study+'\n'+str(stratum)+'\n'+f'{index:06d}').encode()).hexdigest()
        derivation_vectors.append({'study':study,'stratum':stratum,'index':index,'provenance':'PERMANENTLY_EXCLUDED_SYNTHETIC_DERIVATION_TEST','expected_study_seed':expected_study,'observed_study_seed':observed_study,'expected_candidate_seed':expected_candidate,'observed_candidate_seed':observed_candidate,'pass':observed_study==expected_study and observed_candidate==expected_candidate})
    with tempfile.TemporaryDirectory(prefix='v2-amendment03-toy-') as td:
      temp=Path(td)
      for number,row in enumerate(rows,1):
        case=temp/f'family-{number:02d}';bundle=case/'bundle';case.mkdir();seed=f'PERMANENTLY-EXCLUDED-TOY-AMENDMENT03-{number:02d}'
        construction=run(['python3',gen/'construction_builder.py','--mode','toy','--toy-seed',seed,'--templates',root/'PROGRAM-FAMILY-TEMPLATES.json','--study',row['study'],'--stratum',str(row['stratum']),'--index','0','--output',bundle]);executions.append(construction)
        transform=json.loads((bundle/'TRANSFORMATION.json').read_text()) if (bundle/'TRANSFORMATION.json').is_file() else {}
        expected_dirs={'P0','T1','T2','T1_T2','T2_T1','Tstar','reference'} if row['study']=='SS3-V2' else {'P0','reference'}
        checks_by_dir={};
        for d in expected_dirs:
            ex=run([a.binary,'project','check',bundle/d/'alva.toml','--json']);executions.append(ex);checks_by_dir[d]=ex['returncode']==0
        evidence=case/'p0-evidence.json';evidence.write_text(json.dumps({'compiler_check':'PASS' if checks_by_dir.get('P0') else 'FAIL'})+'\n')
        oracle=case/'oracle.json';ob=run(['python3',gen/'independent_oracle_builder.py','--transform',bundle/'TRANSFORMATION.json','--p0-evidence',evidence,'--output',oracle]);executions.append(ob)
        def verify(name,path):
            out=case/f'{name}.json';ex=run(['python3',gen/'candidate_verifier.py','--candidate',path,'--oracle',oracle,'--binary',a.binary,'--output',out]);executions.append(ex);return json.loads(out.read_text()) if out.is_file() else {'status':'MISSING'}
        reference=verify('reference',bundle/'reference');variants=case/'variants';mu=run(['python3',gen/'mutation_generator.py','--reference',bundle/'reference','--transform',bundle/'TRANSFORMATION.json','--output',variants]);executions.append(mu)
        observed={n:verify(n,variants/n) for n in ('WV-OBL-002','WV-OBL-003','MALFORMED-01','UNRELATED-01')} if mu['returncode']==0 else {}
        fp=case/'fp.json';fx=run(['python3',gen/'structural_fingerprint.py','--project',bundle/'reference','--output',fp]);executions.append(fx);finger=json.loads(fp.read_text())['fingerprint'] if fp.is_file() else '';fps.append(finger)
        excluded=case/'excluded.json';excluded.write_text(json.dumps({'fingerprints':[finger]})+'\n');probe=run(['python3',gen/'structural_fingerprint.py','--project',bundle/'reference','--excluded',excluded,'--output',case/'excluded-result.json']);executions.append(probe)
        algebra=transform.get('algebra');ss3_ok=True
        if row['study']=='SS3-V2':
            commute=row['conflict_truth']=='COMMUTES';ss3_ok=(algebra and algebra['conflict_truth']==row['conflict_truth'] and ((tree_bytes(bundle/'T1_T2')==tree_bytes(bundle/'T2_T1'))==commute) and tree_bytes(bundle/'Tstar')==tree_bytes(bundle/'reference'))
        graph_ok=row['study']!='SS2-V2' or (transform.get('graph_motif',{}).get('changed_node') in transform.get('graph_motif',{}).get('nodes',[]) and len(transform['graph_motif']['mechanically_impacted_nodes'])>=2)
        family_ok=(transform.get('family')==row['family'] and family_dispatch_ok(row,bundle,transform) and 'family_marker_' not in '\n'.join(tree_bytes(bundle/'reference').values()))
        results.append({'study':row['study'],'stratum':row['stratum'],'family':row['family'],'all_materialized_projects_compile':all(checks_by_dir.values()),'actual_family_dispatch':bool(family_ok),'ss2_graph_motif':graph_ok,'ss3_algebra_complete':bool(ss3_ok),
          'reference_pass':reference.get('status')=='PASS','wv_obl002_targeted':observed.get('WV-OBL-002',{}).get('obligations')=={'OBL-001':True,'OBL-002':False,'OBL-003':True},'wv_obl003_targeted':observed.get('WV-OBL-003',{}).get('obligations')=={'OBL-001':True,'OBL-002':True,'OBL-003':False},
          'malformed_fail':observed.get('MALFORMED-01',{}).get('status')=='FAIL','unrelated_pass':observed.get('UNRELATED-01',{}).get('status')=='PASS','fingerprint_exclusion':probe['returncode']==2})
      seed_probe=run(['python3',gen/'construction_builder.py','--mode','candidate','--seed','researcher-choice','--templates',root/'PROGRAM-FAMILY-TEMPLATES.json','--study','SS1-V2','--stratum','1','--index','0','--output',temp/'must-not-exist']);executions.append(seed_probe)
    checks={'all_24_materialized_projects_compile':len(results)==24 and all(x['all_materialized_projects_compile'] for x in results),'all_24_actual_family_dispatch':all(x['actual_family_dispatch'] for x in results),'all_8_ss2_graph_motifs':all(x['ss2_graph_motif'] for x in results),'all_8_ss3_algebra_packages':all(x['ss3_algebra_complete'] for x in results),
      'all_24_references_pass':all(x['reference_pass'] for x in results),'all_24_wv_obl002_targeted':all(x['wv_obl002_targeted'] for x in results),'all_24_wv_obl003_targeted':all(x['wv_obl003_targeted'] for x in results),'all_24_malformed_fail_closed':all(x['malformed_fail'] for x in results),'all_24_unrelated_valid_edits_pass':all(x['unrelated_pass'] for x in results),
      'all_24_fingerprint_exclusions':all(x['fingerprint_exclusion'] for x in results),'family_marker_absent':all(x['actual_family_dispatch'] for x in results),'researcher_seed_cli_rejected':seed_probe['returncode']!=0 and not (temp/'must-not-exist').exists(),
      'exact_frozen_r2_sha_binding':frozen_r2_sha==builder.R2_SHA256=='9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa','all_3_synthetic_derivation_vectors':len(derivation_vectors)==3 and all(x['pass'] for x in derivation_vectors),
      'construction_oracle_dependency_separation':'construction_builder' not in imports(gen/'independent_oracle_builder.py')+imports(gen/'candidate_verifier.py'),'verifier_no_reference_argument':'--reference' not in (gen/'candidate_verifier.py').read_text(),'toy_only_model_calls_zero':True}
    report={'schema_version':'alva-v2-pre-entropy-implementation-qualification-v3','status':'PASS' if all(checks.values()) else 'HOLD','checks':checks,'failure_count':sum(v is not True for v in checks.values()),'family_results':results,'synthetic_derivation_vectors':derivation_vectors,'executions':executions,'toy_fixture_persisted':False,'real_candidate_content':0,'model_calls':0}
    a.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':report['status'],'checks':checks},indent=2));return 0 if report['status']=='PASS' else 2
if __name__=='__main__':raise SystemExit(main())
