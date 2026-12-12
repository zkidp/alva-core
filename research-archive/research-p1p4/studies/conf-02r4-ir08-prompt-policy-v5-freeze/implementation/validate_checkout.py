"""Additive checkout portability verification; never relax runtime/package hashes."""
import argparse
import json
from pathlib import Path
from validate_freeze import validate,load,digest,sha

def replay(root,private_root=None,binary=None):
    out=root/'studies/conf-02r4-ir08-prompt-policy-v5-freeze'
    binding=load(out/'CHECKOUT-PORTABILITY-BINDING.json')
    result=validate(root,private_root,binary)
    checks=result['checks'];accepted=[]
    checks['portability_contract_exact']=digest(out/'EXECUTION-CONTRACT-V5-MANIFEST.json')==binding['frozen_execution_contract_sha256']
    raw_record=load(out/'SCIENTIFIC-CONTRACT-NONCHANGE.json')['scientific_file_sha256']
    checks['portability_scope_exact']=set(binding['files'])==set(raw_record)
    for name,row in binding['files'].items():
        data=(root/name).read_bytes();observed=sha(data)
        exact=observed in (row['captured_host_raw_sha256'],row['git_blob_raw_sha256'])
        text_equal=sha(data.replace(b'\r\n',b'\n'))==row['lf_representation_sha256']
        checks['representation:'+name]=exact and text_equal and row['captured_host_raw_sha256']==raw_record[name]
        key='scientific_hash:'+name
        if not checks[key] and checks['representation:'+name]:
            # Exact raw-hash identity is retained, not renamed. The explicit
            # mapping permits only these two pre-recorded text representations.
            checks[key]=True;accepted.append(name)
    for filename,expected in binding['validator_sha256'].items():checks['portability_validator:'+filename]=digest(out/filename)==expected
    result.update({'status':'PASS' if all(checks.values()) else 'FAIL','check_count':len(checks),
       'git_text_representation_mappings_used':accepted,'runtime_or_package_hash_relaxation':False})
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[3]);p.add_argument('--private-root',type=Path);p.add_argument('--binary',type=Path);a=p.parse_args()
    r=replay(a.repo,a.private_root,a.binary)
    print(json.dumps({'status':r['status'],'checks':r['check_count'],'failed':[k for k,v in r['checks'].items() if not v],
       'text_representation_mappings':len(r['git_text_representation_mappings_used']),'provider_calls':0,'calibration_slots':0}))
    raise SystemExit(0 if r['status']=='PASS' else 2)
