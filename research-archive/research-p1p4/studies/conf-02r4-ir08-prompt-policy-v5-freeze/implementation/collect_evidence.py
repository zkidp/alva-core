"""Export hash-only V5 evidence; do not open historical tasks or trajectories."""
import json
import platform
import subprocess
import zipfile
from pathlib import Path
from contract_engine import canonical,sha
from provider_contract import visible_hash

ROOT=Path('/srv/alva/execution/conf-02r4-ir08-v5')
BINARY=Path('/srv/alva/evidence/ss2-execution-prep/g1/bin/alva')

def load(p):return json.loads(p.read_bytes())
def digest(p):return sha(p.read_bytes())
def write(p,v):
    with p.open('xb') as f:f.write(canonical(v)+b'\n')

if __name__=='__main__':
    private=ROOT/'private-qualified'
    m=load(private/'PRIVATE-MANIFEST.json');q=load(private/'QUALIFICATION-RAW.json')
    z=load(private/'ZERO-MODEL-RAW.json');l=load(private/'LIFECYCLE-RAW.json');p=load(private/'PROMPT-POLICY-RAW.json')
    checks={};packages=[]
    checks['manifest_aggregate']=sha(canonical({k:v for k,v in m.items() if k!='aggregate_private_manifest_sha256'}))==m['aggregate_private_manifest_sha256']
    for row in m['packages']:
        path=private/'packages'/(row['template_id']+'.json');v=load(path)
        checks[row['template_id']+':aggregate']=sha(canonical({k:w for k,w in v.items() if k!='aggregate_package_sha256'}))==row['aggregate_package_sha256']==v['aggregate_package_sha256']
        checks[row['template_id']+':components']=all(sha(canonical(v[k]))==expected for k,expected in row['component_sha256'].items())
        packages.append({**row,'raw_package_sha256':digest(path),'initial_request_sha256':visible_hash(v)})
    checks['package_qualification']=q['status']=='PASS' and len(q['packages'])==8 and all(x['status']=='PASS' and all(x['checks'].values()) for x in q['packages'])
    checks['common_path']=z['status']=='PASS' and all(z['checks'].values())
    checks['lifecycle']=l['status']=='PASS' and all(l['checks'].values())
    checks['prompt_policy']=p['status']=='PASS' and all(p['checks'].values()) and all(p['scheduler_checks'].values())
    checks['canonical_binary']=digest(BINARY)=='d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad'
    version=subprocess.check_output([str(BINARY),'--version'],text=True).strip()
    checks['canonical_version']=version=='alva 0.14.1-preview.2'
    assert all(checks.values()),checks
    # Archive already completed qualification only, including the failed first
    # builder/materialization and additive correction. No API credential exists.
    files=sorted(f for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts)
    raw_manifest={str(f.relative_to(ROOT)):digest(f) for f in files}
    write(ROOT/'PRIVATE-EVIDENCE-MANIFEST.json',raw_manifest)
    archive=ROOT/'CONF-02R4-IR08-PRIVATE-EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as zipf:
        for f in files+[ROOT/'PRIVATE-EVIDENCE-MANIFEST.json']:zipf.write(f,str(f.relative_to(ROOT)))
    result={'status':'PASS','checks':checks,'manifest':{**m,'packages':packages},
      'qualification':{'status':q['status'],'packages':[{'template_id':x['template_id'],'status':x['status'],'checks':x['checks'],
           'mutants':[{'mutant_id':r['mutant_id'],'rejected':r['rejected']} for r in x['mutants']]} for x in q['packages']]},
      'common_path':{'status':z['status'],'checks':z['checks'],'check_count':z['check_count'],'replay_count':len(z['replays']),'synthetic_provider_replays':z['synthetic_provider_replays']},
      'lifecycle':{'status':l['status'],'checks':l['checks'],'check_count':l['check_count']},
      'prompt_policy':p,'correction':load(private/'CORRECTION-LEDGER.json'),
      'fixture_binding':load(ROOT/'fixture/BINDING.json'),
      'private_raw_hashes':{str(f.relative_to(ROOT)):digest(f) for f in [private/n for n in ('PRIVATE-MANIFEST.json','QUALIFICATION-RAW.json','ZERO-MODEL-RAW.json','LIFECYCLE-RAW.json','PROMPT-POLICY-RAW.json','CORRECTION-LEDGER.json')]},
      'private_builder_sha256':digest(ROOT/'private/private_pool_builder.py'),
      'private_correction_sha256':digest(ROOT/'private/correct_variant_materialization.py'),
      'implementation_sha256':{f'implementation/{f.name}':digest(f) for f in sorted((ROOT/'implementation').glob('*.py'))},
      'environment':{'host':'zip','python':platform.python_version(),'platform':platform.platform(),'kernel':platform.release(),
                     'core_binary_sha256':digest(BINARY),'core_binary_version':version},
      'private_archive':{'path':str(archive),'sha256':digest(archive),'file_count':len(files)+1,
                         'manifest_sha256':digest(ROOT/'PRIVATE-EVIDENCE-MANIFEST.json')},
      'provider_calls':0,'input_token_calls':0,'model_generation_calls':0,'calibration_slots':0}
    write(ROOT/'PUBLIC-EVIDENCE.json',result)
    print(json.dumps({'status':result['status'],'archive_sha256':result['private_archive']['sha256'],'file_count':len(files)+1,'public_evidence_sha256':digest(ROOT/'PUBLIC-EVIDENCE.json')}))
