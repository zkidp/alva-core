"""Zero-model qualification for the complete private CAL2 pool."""
from __future__ import annotations
import json,tempfile
from pathlib import Path
from contract_engine import materialize,project_check,run_cases

def assess(tree,package,binary):
    with tempfile.TemporaryDirectory(prefix='conf-cal2-q-') as td:
        root=Path(td);materialize(tree,root);check=project_check(binary,root,package['public_check_contract']['timeout_ms'])
    return {'check':check,'public':run_cases(tree,package['public_behavioral_verifier']),'hidden':run_cases(tree,package['hidden_acceptance']),'regression':run_cases(tree,package['regression_suite'])}

def qualify(package,binary):
    initial=assess(package['initial_source_tree'],package,binary);ref=assess(package['canonical_reference_tree'],package,binary)
    mutants=[]
    for m in package['qualification_mutants']:
        a=assess(m['tree'],package,binary); rejected=any(a[k]['status']=='FAIL' for k in ('check','public','hidden','regression'));mutants.append({'mutant_id':m['mutant_id'],'rejected':rejected,'results':a})
    intended=package['intended_stratum'];initial_expected=(initial['check']['status']=='FAIL') if intended=='C' else (initial['check']['status']=='PASS' and initial['public']['status']=='FAIL')
    checks={'initial_expected_bottleneck_shape':initial_expected,'initial_regression_pass':initial['regression']['status']=='PASS','initial_not_end_to_end_complete':not all(initial[k]['status']=='PASS' for k in ('check','public','hidden','regression')),'reference_all_pass':all(ref[k]['status']=='PASS' for k in ('check','public','hidden','regression')),'all_mutants_rejected':all(x['rejected'] for x in mutants),'scorer_non_vacuous':any(x['results']['hidden']['status']=='FAIL' for x in mutants) and any(x['results']['regression']['status']=='FAIL' for x in mutants)}
    return {'template_id':package['template_id'],'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'initial':initial,'reference':ref,'mutants':mutants}

def run(package_dir:Path,binary:Path):
    rows=[qualify(json.loads(p.read_text()),binary) for p in sorted(package_dir.glob('*.json'))]
    return {'schema':'alva.conf.cal2.qualification.v1','status':'PASS' if len(rows)==8 and all(r['status']=='PASS' for r in rows) else 'FAIL','packages':rows,'package_count':len(rows),'model_calls':0}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--packages',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.packages,a.binary);a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':r['status'],'packages':r['package_count']}));raise SystemExit(0 if r['status']=='PASS' else 2)
