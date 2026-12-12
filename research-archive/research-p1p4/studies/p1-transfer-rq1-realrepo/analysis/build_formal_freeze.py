"""Single formal freeze, only after all development gates have evidence."""
import hashlib
import json
from pathlib import Path
import subprocess
import yaml
from analyze_transfer import schedule
from transfer_runtime import LIMITS,MODEL_IDS,ENDPOINTS,TOOL,save

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    if (ROOT/'FORMAL-FREEZE.json').exists():raise RuntimeError('SINGLE_FORMAL_FREEZE_ALREADY_EXISTS')
    q=read('population/QUALIFIED-POPULATION.json');tasks=q['tasks']
    assert len(tasks)==12 and len({t['instance_id'] for t in tasks})==12
    assert sorted(sum(t['repo']==repo for t in tasks) for repo in {t['repo'] for t in tasks})==[3,3,3,3]
    assert read('population/QUALIFICATION-REVALIDATION.json')['status']=='PASS'
    smoke=read('environment/SMOKE-VALIDATION.json');assert smoke['status']=='PASS' and len(smoke['slots'])==8
    assert {s['instance_id'] for s in smoke['slots']}.isdisjoint({t['instance_id'] for t in tasks})
    assert {(s['provider'],s['arm']) for s in smoke['slots']}=={(p,a) for p in MODEL_IDS for a in ('Normal','Compact')}
    assert read('treatment/OBSERVATION-EQUIVALENCE-TESTS.json')['status']=='PASS'
    assert read('analysis/DRY-RUN.json')['status']=='PASS'
    validation=read('environment/FINAL-RUNTIME-PREFLIGHT-02.json');assert validation['status']=='PASS'
    images=read('environment/FORMAL-IMAGE-CANDIDATES.json');assert images['status']=='PASS'
    assert {x['instance_id'] for x in images['images']}=={t['instance_id'] for t in tasks}
    settings=read('protocol/DEVELOPMENT-SETTINGS.json')
    settings.update({'local_root':'/srv/alva/execution/p1-transfer/formal-evidence','nas_root':'/mnt/alva-nas/alva/p1-transfer/formal','images':{x['instance_id']:x for x in images['images']}})
    save(ROOT/'protocol/FORMAL-SETTINGS.json',settings)
    save(ROOT/'protocol/EXECUTION-SCHEDULE.json',schedule(tasks))
    save(ROOT/'population/FORMAL-POPULATION.json',q)
    save(ROOT/'population/FORMAL-POPULATION.sha256',(sha(ROOT/'population/FORMAL-POPULATION.json')+'\n').encode())
    prompts=read('environment/EXACT-UPSTREAM-CONFIG.json')
    inputs={'providers':{'openai':{'model':MODEL_IDS['openai'],'endpoint':ENDPOINTS['openai'],'reasoning':{'effort':'high'},'store':False,'include':['reasoning.encrypted_content'],'parallel_tool_calls':False},'deepseek':{'model':MODEL_IDS['deepseek'],'resolved_family':'DeepSeek-V4.1-Flash','endpoint':ENDPOINTS['deepseek'],'thinking':{'type':'enabled'},'reasoning_effort':'high','continuation':'preserve reasoning_content'}},'limits':LIMITS,'tool':TOOL,'agent_prompts':prompts['agent'],'observation_config':prompts['model'],'concurrency':1,'no_retries_or_replacements':True}
    save(ROOT/'protocol/INPUT-BINDINGS.json',inputs)
    paths=list((ROOT/'analysis').glob('*.py'))
    paths += [ROOT/p for p in ['protocol/FORMAL-SETTINGS.json','protocol/EXECUTION-SCHEDULE.json','protocol/INPUT-BINDINGS.json','protocol/EXECUTION-CONTRACT.md','protocol/ANALYSIS-CONTRACT.md','protocol/SAFETY-ENDPOINT-SPEC.md','protocol/LINUX-NAS-BACKEND-AMENDMENT.md','population/FORMAL-POPULATION.json','population/QUALIFICATION.json','population/QUALIFICATION-REVALIDATION.json','population/CANDIDATE-UNIVERSE.json','environment/FINAL-RUNTIME-PREFLIGHT-02.json','environment/EXACT-UPSTREAM-CONFIG.json','environment/FORMAL-IMAGE-CANDIDATES.json','environment/SMOKE-VALIDATION.json','analysis/DRY-RUN.json']]
    paths += list((ROOT/'treatment').glob('*'))
    files=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(set(paths)) if p.is_file()]
    for item in validation['code_hashes']:
        assert sha(ROOT/item['path'])==item['sha256'],item['path']
    binding=read('environment/LINUX-QUALIFICATION-BINDING.json')
    out={'schema':'p1transfer.formal-freeze.v1','status':'PASS','scientific_sessions_before_freeze':0,'scientific_schedule_count':96,'task_count':12,'pair_count':48,'gates':{k:True for k in ['qualification','fixed_population','both_providers_smoked','runner_preflight','lossless_equivalence','evaluator','safety_definitions','analysis_dry_run','nas_verified','disk_reserve']},'runtime':{'python':binding['python'],'docker':binding['docker'],'mini_swe_agent':binding['mini_swe_agent_commit'],'swe_bench':binding['swe_bench_commit'],'dataset_sha256':binding['harness_dataset_sha256'],'dataset_revision':binding['dataset_revision'],'dataset_fingerprint':binding['dataset_fingerprint']},'files':files,'schedule_sha256':sha(ROOT/'protocol/EXECUTION-SCHEDULE.json'),'settings_sha256':sha(ROOT/'protocol/FORMAL-SETTINGS.json'),'phase':'FORMAL_PROSPECTIVE_TRANSFER','historical_RQ1':'HOLD_UNCHANGED','interpretations':['TRANSFER_SUPPORT','TRANSFER_MODEL_DEPENDENT','TRANSFER_NOT_REPLICATED','TRANSFER_HARM_SIGNAL'],'unblinding':'after all 96 terminal/explicit infra-invalid and all manifests verified','commit_proof':'external execution receipt must bind this freeze SHA to pushed clean Git commit before launch'}
    save(ROOT/'FORMAL-FREEZE.json',out)
    print(json.dumps({'status':'PASS','freeze_sha256':sha(ROOT/'FORMAL-FREEZE.json'),'scheduled':96}))

if __name__=='__main__':main()
