"""Read-only public/private hash replay. No network, provider or calibration run."""
import argparse
import collections
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

def cb(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def load(p):return json.loads(p.read_bytes())
def digest(p):return sha(p.read_bytes())

def validate(root,private_root=None,binary=None):
    out=root/'studies/conf-02r4-ir08-prompt-policy-v5-freeze'
    c=load(out/'EXECUTION-CONTRACT-V5-MANIFEST.json');checks={}
    for group in ('implementation_sha256','artifact_sha256'):
        for k,v in c[group].items():checks['hash:'+k]=digest(out/k)==v
    v=load(out/'VALIDATION.json');checks['validation_flags']=v['failure_count']==0 and all(v['checks'].values())
    spec=load(out/'CALIBRATION-V5-EXECUTION-SPEC.json');m=load(out/'CALIBRATION-V5-MANIFEST.json')
    checks['schedule_digest']=sha(cb(spec['schedule']))==c['schedule_sha256']==v['schedule_sha256']
    checks['schedule_order']=[r['slot'] for r in spec['schedule']]==list(range(1,481))
    counts=collections.Counter((r['template_id'],r['arm']) for r in spec['schedule'])
    checks['balance']=len(counts)==24 and set(counts.values())=={20}
    checks['schedule_template_set']={x[0] for x in counts}=={r['template_id'] for r in m['packages']}
    q=load(out/'CALIBRATION-V5-QUALIFICATION.json');z=load(out/'ZERO-MODEL-V5-VALIDATION.json')
    p=load(out/'PROMPT-POLICY-FIXTURE-VALIDATION.json');s=load(out/'SCHEDULER-CANDIDATE-LOCAL-VALIDATION.json')
    checks['8_qualified']=q['passed']==8 and len(q['packages'])==8 and all(r['status']=='PASS' and all(r['checks'].values()) for r in q['packages'])
    total=sum(len(r['checks']) for r in q['packages'])
    for name,r in [('common',z['common_path']),('lifecycle',z['lifecycle']),('policy',p),('scheduler',s)]:
        checks[name+'_tests']=r['status']=='PASS' and len(r['checks'])==r['check_count'] and all(r['checks'].values());total+=len(r['checks'])
    checks['test_count']=total==z['total_checks']==z['passed']==v['total_zero_model_checks']
    pol=load(out/'PROMPT-POLICY-DISPOSITION-SPEC.json')
    checks['exact_predicate']=pol['predicate']=={'http_status':400,'error.type':'invalid_request_error','error.code':'invalid_prompt','matching':'EXACT_CONJUNCTION'}
    checks['exact_disposition']=pol['terminal']=='PROVIDER_PROMPT_REJECTED' and pol['classification']=='OTHER_OPEN' and pol['correctness']==0 and pol['denominator_included'] and not any(pol[k] for k in ('retry','replacement','execute_provider_output','further_request_this_slot'))
    changes=load(out/'SCIENTIFIC-CONTRACT-NONCHANGE.json')
    for k,expected in changes['scientific_file_sha256'].items():checks['scientific_hash:'+k]=digest(root/k)==expected
    old=load(root/'studies/conf-02r3-ir07-provider-lifecycle-v4-freeze/EXECUTION-CONTRACT-V4-MANIFEST.json')
    for n in changes['inherited_runtime_exact_hash_checks']:checks['inherited:'+n]=c['implementation_sha256']['implementation/'+n]==old['implementation_sha256']['implementation/'+n]
    auth=load(out/'REAUTHORIZATION.json')
    checks['authorization_binding']=auth['node']=='CONF-02R5' and auth['start_slot']==1 and auth['slots']==480 and auth['schedule_sha256']==c['schedule_sha256'] and auth['private_aggregate_sha256']==c['private_aggregate_manifest_sha256'] and auth['execution_spec_sha256']==digest(out/'CALIBRATION-V5-EXECUTION-SPEC.json')
    checks['no_execution']=auth['not_executed_in_ir08'] and v['provider_calls']==v['input_token_calls']==v['model_generation_calls']==v['calibration_slots']==0
    historical=load(out/'HISTORICAL-ISOLATION.json')
    checks['historical_isolation']=all(historical['component_hash_disjoint_v2_v3_v4'].values()) and not historical['template_id_intersection'] and not historical['entropy_label_intersection'] and historical['v4_scientific_results_inspected']==0
    if (root/'.git').exists():
        # Metadata comparison only: no historical scientific contents opened.
        args=['git','diff','--name-status',c['evidence_start'],'HEAD']
        diff=subprocess.check_output(args,cwd=root,text=True).splitlines()
        checks['only_additive_ir08_git_changes']=bool(diff) and all(x.startswith('A\tstudies/conf-02r4-ir08-prompt-policy-v5-freeze/') for x in diff)
    if private_root is not None:
        pm=load(private_root/'PRIVATE-MANIFEST.json')
        checks['private_aggregate']=sha(cb({k:v for k,v in pm.items() if k!='aggregate_private_manifest_sha256'}))==pm['aggregate_private_manifest_sha256']==c['private_aggregate_manifest_sha256']
        checks['private_row_count']=len(pm['packages'])==8
        for r in m['packages']:
            path=private_root/'packages'/(r['template_id']+'.json');pkg=load(path)
            checks[r['template_id']+':raw']=digest(path)==r['raw_package_sha256']
            checks[r['template_id']+':aggregate']=sha(cb({k:v for k,v in pkg.items() if k!='aggregate_package_sha256'}))==pkg['aggregate_package_sha256']==r['aggregate_package_sha256']
            checks[r['template_id']+':components']=all(sha(cb(pkg[k]))==v for k,v in r['component_sha256'].items())
        parent=private_root.parent;pb=load(out/'PRIVATE-EVIDENCE-BINDING.json')
        checks['private_builder']=digest(parent/'private/private_pool_builder.py')==c['private_builder_sha256']
        checks['private_correction']=digest(parent/'private/correct_variant_materialization.py')==c['private_correction_sha256']
        archive=Path(pb['archive']['path']);checks['private_archive']=digest(archive)==pb['archive']['sha256']
        with zipfile.ZipFile(archive) as zipf:
            raw=zipf.read('PRIVATE-EVIDENCE-MANIFEST.json');rm=json.loads(raw)
            checks['private_archive_manifest']=sha(raw)==pb['archive']['manifest_sha256']
            checks['archive_members']=set(zipf.namelist())==set(rm)|{'PRIVATE-EVIDENCE-MANIFEST.json'}
            checks['archive_member_hashes']=all(sha(zipf.read(k))==v for k,v in rm.items())
    if binary is not None:
        checks['binary_hash']=digest(binary)==c['core_binary_sha256']
        checks['binary_version']=subprocess.check_output([str(binary),'--version'],text=True).strip()=='alva 0.14.1-preview.2'
    return {'status':'PASS' if all(checks.values()) else 'FAIL','check_count':len(checks),'checks':checks,
            'private_validation':private_root is not None,'provider_calls':0,'calibration_slots':0}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[3]);p.add_argument('--private-root',type=Path);p.add_argument('--binary',type=Path);a=p.parse_args()
    result=validate(a.repo,a.private_root,a.binary)
    print(json.dumps({'status':result['status'],'check_count':result['check_count'],'failed':[k for k,v in result['checks'].items() if not v],'private_validation':result['private_validation'],'provider_calls':0,'calibration_slots':0}))
    raise SystemExit(0 if result['status']=='PASS' else 2)
