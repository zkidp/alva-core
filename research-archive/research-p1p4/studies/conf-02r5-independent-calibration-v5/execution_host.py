"""Blind operational CONF-02R5 host; exact V5 runner, no outcome summaries."""
import argparse
import collections
import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime,timezone
from pathlib import Path

BASE=Path('/srv/alva/execution/conf-02r5-v5')
FROZEN=BASE/'frozen'
PRIVATE=Path('/srv/alva/execution/conf-02r4-ir08-v5/private-qualified')
BINARY=Path('/srv/alva/evidence/ss2-execution-prep/g1/bin/alva')
START='62091218ade10e66a5ba1977a497712d4ffc4e0f'
AGGREGATE='74164640b72906ad944896ba370da6e03984103aa20ec72c997a86e575c9c7d5'
SCHEDULE='51be7dcef7cc6aa17633c68ffae23993cd8b09e3a12a7b5de9825caf1f298cc8'
SPEC='27fc070958b4f7c36cea5712164e423d000c713135ee5f0d35b1cd575880d127'
BINARY_SHA='d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad'

def cb(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def now():return datetime.now(timezone.utc).isoformat()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(cb(value)+b'\n')

def preflight():
    contract=load(FROZEN/'EXECUTION-CONTRACT-V5-MANIFEST.json');checks={};hashes={}
    for group in ('implementation_sha256','artifact_sha256'):
        for name,expected in contract[group].items():
            actual=sha((FROZEN/name).read_bytes());hashes[name]={'expected':expected,'actual':actual};checks['hash:'+name]=actual==expected
    spec=load(FROZEN/'CALIBRATION-V5-EXECUTION-SPEC.json')
    checks['authorized_start']=contract['evidence_start']=='5ad7dc426e9b599817c322a21af83d11385fa8bf'
    checks['execution_spec']=sha((FROZEN/'CALIBRATION-V5-EXECUTION-SPEC.json').read_bytes())==SPEC
    checks['schedule_hash']=sha(cb(spec['schedule']))==SCHEDULE==contract['schedule_sha256']
    checks['schedule_order']=[r['slot'] for r in spec['schedule']]==list(range(1,481))
    counts=collections.Counter((r['template_id'],r['arm']) for r in spec['schedule'])
    checks['schedule_balance']=len(counts)==24 and set(counts.values())=={20}
    checks['execution_authorized']=spec['calibration_execution']=='AUTHORIZED_AS_CONF_02R5' and spec['runner_authorization_token']=='CALIBRATION_EXECUTION_AUTHORIZED_V5'
    manifest=load(PRIVATE/'PRIVATE-MANIFEST.json');base=dict(manifest);base.pop('aggregate_private_manifest_sha256')
    checks['private_aggregate']=sha(cb(base))==manifest['aggregate_private_manifest_sha256']==AGGREGATE==contract['private_aggregate_manifest_sha256']
    packages={}
    for row in manifest['packages']:
        path=PRIVATE/'packages'/(row['template_id']+'.json');p=load(path);body=dict(p);body.pop('aggregate_package_sha256')
        checks['package:'+row['template_id']]=sha(cb(body))==p['aggregate_package_sha256']==row['aggregate_package_sha256']
        checks['raw-package:'+row['template_id']]=sha(path.read_bytes())==next(x['raw_package_sha256'] for x in load(FROZEN/'CALIBRATION-V5-MANIFEST.json')['packages'] if x['template_id']==row['template_id'])
        for name,expected in row['component_sha256'].items():checks['component:'+row['template_id']+':'+name]=sha(cb(p[name]))==expected==p['component_sha256'][name]
        checks['namespace:'+row['template_id']]=p['namespace']=='ALVA-CONF-CALIBRATION-V5';packages[p['template_id']]=p
    checks['package_set']=len(packages)==len(list((PRIVATE/'packages').glob('*.json')))==8 and {r['template_id'] for r in spec['schedule']}==set(packages)
    checks['core_binary']=sha(BINARY.read_bytes())==BINARY_SHA==contract['core_binary_sha256']
    version=subprocess.check_output([str(BINARY),'--version'],text=True).strip();checks['core_version']=version=='alva 0.14.1-preview.2'
    checks['fresh_raw_root']=not (BASE/'raw').exists() and not (BASE/'EXECUTION-TERMINAL.json').exists()
    checks['runner_raw_first']='write_raw_once(raw_path,raw)' in (FROZEN/'implementation/run_calibration.py').read_text()
    checks['candidate_local_scheduler']='execute_schedule' in (FROZEN/'implementation/run_calibration.py').read_text()
    checks['exact_prompt_policy']='ProviderPromptRejected' in (FROZEN/'implementation/run_calibration.py').read_text()
    checks['common_path_bound']='implementation/support_runtime.py' in contract['implementation_sha256']
    checks['token_admission_bound']='implementation/token_admission.py' in contract['implementation_sha256']
    checks['hidden_scorer_bound']='implementation/hidden_scorer.py' in contract['implementation_sha256']
    checks['archive_writer_bound']='implementation/session_runner.py' in contract['implementation_sha256']
    replay=subprocess.run(['python3','-B',str(FROZEN/'implementation/validate_checkout.py'),'--repo',str(BASE/'git-root'),
      '--private-root',str(PRIVATE),'--binary',str(BINARY)],capture_output=True,text=True)
    checks['complete_ir08_replay']=replay.returncode==0 and '"status": "PASS"' in replay.stdout
    result={'status':'PASS' if all(checks.values()) else 'HOLD_CONF_02R5_PRE_EXECUTION_BINDING',
      'checks':checks,'check_count':len(checks),'hashes':hashes,'research_start':START,'private_aggregate_sha256':AGGREGATE,
      'schedule_sha256':SCHEDULE,'execution_spec_sha256':SPEC,'binary_sha256':BINARY_SHA,'binary_version':version,
      'environment':{'host':platform.node(),'python':platform.python_version(),'platform':platform.platform()},
      'credential_source':'SSH_STDIN_MEMORY_ONLY','credential_present':False,'credential_persisted':False,
      'input_token_calls':0,'generation_requests':0,'calibration_slots':0,'scientific_outcomes_inspected':0,'time':now()}
    return result,spec,packages

def execute(key,pre,spec,packages):
    sys.path.insert(0,str(FROZEN/'implementation'))
    from run_calibration import Provider,execute_slot
    from session_runner import write_once
    calls={'preflight_input_token_calls':0,'slot_input_token_calls':0,'generation_requests':0}
    class AccountedProvider(Provider):
        def post(self,url,body,timeout):
            kind='input_token' if url.endswith('/input_tokens') else 'generation'
            if kind=='input_token':
                field='preflight_input_token_calls' if self.slot==0 else 'slot_input_token_calls'
            else:field='generation_requests'
            calls[field]+=1;ordinal=sum(calls.values());stem=BASE/'transport'/f'{ordinal:07d}'
            write(stem.with_suffix('.start.json'),{'slot':self.slot,'kind':kind,'request_sha256':sha(cb(body)),'time':now()})
            status,raw,rid=super().post(url,body,timeout)
            write(stem.with_suffix('.receipt.json'),{'slot':self.slot,'kind':kind,'http_status':status,'request_id':rid,'body_sha256':sha(raw),'body_bytes':len(raw),'time':now()})
            return status,raw,rid
    provider=AccountedProvider(key);provider.slot=0
    synthetic={'model':'gpt-5.6-luna','reasoning':{'effort':'high'},'instructions':'CONF-02R5 credential validation only; no calibration task.',
      'input':'Synthetic non-calibration token-count probe.','tools':[],'tool_choice':'auto','parallel_tool_calls':False,'truncation':'disabled'}
    try:
        count,receipt=provider.count(synthetic)
        write(BASE/'CREDENTIAL-PROBE.json',{'status':'PASS','object':'response.input_tokens','input_tokens_nonnegative':type(count)is int and count>=0,
          'http_status':receipt['http_status'],'request_id':receipt['request_id'],'response_sha256':receipt['response_sha256'],
          'generation_requests':0,'secret_persisted':False,'time':now()})
    except Exception as exc:
        write(BASE/'CREDENTIAL-PROBE.json',{'status':'HOLD_CONF_02R5_CREDENTIAL_OR_INPUT_TOKEN_PREFLIGHT','error_type':type(exc).__name__,
          'generation_requests':0,'secret_persisted':False,'time':now()})
        write(BASE/'EXECUTION-TERMINAL.json',{'status':'HOLD_CONF_02R5_CREDENTIAL_OR_INPUT_TOKEN_PREFLIGHT','disposed':0,'calls':calls,'retry_count':0,'time':now()});return
    (BASE/'raw').mkdir(exist_ok=False);disposed=0
    for row in spec['schedule']:
        provider.slot=row['slot'];write(BASE/'progress'/f'{row["slot"]:03d}.start.json',{'slot':row['slot'],'time':now()})
        try:
            execute_slot(packages[row['template_id']],row,BINARY,BASE/'raw',provider)
            archive=BASE/'raw'/f'{row["slot"]:03d}';manifest=load(archive/'ARCHIVE-MANIFEST.json')
            if not all(sha((archive/name).read_bytes())==expected for name,expected in manifest['files'].items()):raise RuntimeError('ARCHIVE_HASH_MISMATCH')
            disposed+=1;write(BASE/'progress'/f'{row["slot"]:03d}.closed.json',{'slot':row['slot'],'disposed':disposed,'archive_integrity':'PASS','calls':dict(calls),'time':now()})
        except Exception as exc:
            write(BASE/'EXECUTION-TERMINAL.json',{'status':'HOLD_CONF_02R5_EXECUTION','slot':row['slot'],'disposed':disposed,'error_type':type(exc).__name__,
              'message':str(exc),'calls':calls,'retry_count':0,'time':now()})
            print(json.dumps({'status':'HOLD','slot':row['slot'],'disposed':disposed,'error_type':type(exc).__name__}),flush=True);return
    write(BASE/'EXECUTION-TERMINAL.json',{'status':'ALL_480_CLOSED','disposed':disposed,'calls':calls,'retry_count':0,'time':now()})
    print('ALL_480_CLOSED',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--start',action='store_true');a=p.parse_args();os.umask(0o077)
    result,spec,packages=preflight()
    if not a.start:print(json.dumps(result));raise SystemExit(0 if result['status']=='PASS' else 2)
    key=sys.stdin.readline().strip();result['credential_present']=bool(key);write(BASE/'PREFLIGHT-VALIDATION.json',result)
    if result['status']!='PASS' or not key:
        write(BASE/'EXECUTION-TERMINAL.json',{'status':'HOLD_CONF_02R5_PREFLIGHT','disposed':0,'provider_generation_requests':0,'time':now()});raise SystemExit(2)
    pid=os.fork()
    if pid:print(json.dumps({'pid':pid,'state':'LAUNCHED','preflight_checks':result['check_count']}));raise SystemExit(0)
    os.setsid();log=os.open(str(BASE/'run.log'),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);null=os.open('/dev/null',os.O_RDONLY);os.dup2(null,0);os.dup2(log,1);os.dup2(log,2)
    try:execute(key,result,spec,packages)
    finally:key=None
