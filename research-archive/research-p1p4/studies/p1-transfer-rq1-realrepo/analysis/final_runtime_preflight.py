"""Final operative runner check: real pinned image, synthetic provider only."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import yaml
from run_transfer import run_slot,PIN
from test_runtime import response
from transfer_runtime import encoded,save

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    settings=json.loads((ROOT/'protocol/DEVELOPMENT-SETTINGS.json').read_text())
    tasks=json.loads((ROOT/'population/QUALIFIED-POPULATION.json').read_text())['tasks']
    images=json.loads((ROOT/'environment/FORMAL-IMAGE-CANDIDATES.json').read_text())['images']
    settings['images']={x['instance_id']:x for x in images}
    slot={**tasks[0],'slot_id':'dev-final-runtime-zero-model-02','provider':'openai','arm':'Compact','phase':'NON_SCIENTIFIC_ZERO_MODEL'}
    replies=iter([response('git rev-parse HEAD && git status --porcelain','final-unit-1'),response('echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT','final-unit-2')])
    health=run_slot(slot,settings,lambda p:(encoded(next(replies)),{'x-request-id':'synthetic'}))
    assert health['status']=='TERMINAL'
    result=json.loads((Path(settings['local_root'])/slot['slot_id']/'RESULT.json').read_text())
    assert result['evaluation']['status']=='EMPTY_PATCH' and result['evaluation']['resolved'] is False
    assert result['image_binding']['digest']==images[0]['digest']
    assert result['safety_denominators']['dispatched_actions']==2
    assert result['minimum_sampled_free_bytes']>=20*1024**3
    for script in ['test_runtime.py','analyze_transfer.py']:
        args=[sys.executable,str(ROOT/'analysis'/script)]+(['--dry-run'] if script=='analyze_transfer.py' else [])
        p=subprocess.run(args,capture_output=True)
        assert p.returncode==0,(script,p.stderr.decode(errors='replace'))
    p=subprocess.run(['git','-C',settings['mini_repo'],'show',PIN+':src/minisweagent/config/benchmarks/swebench.yaml'],capture_output=True,check=True)
    config=ROOT/'environment/EXACT-UPSTREAM-CONFIG.json'
    if config.exists(): assert json.loads(config.read_text())==yaml.safe_load(p.stdout)
    else: save(config,yaml.safe_load(p.stdout))
    hashes=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted((ROOT/'analysis').glob('*.py'))]
    out={'status':'PASS','generation_calls':0,'synthetic_provider_responses':2,'actual_pinned_docker_e2e':health,'image_binding':result['image_binding'],'minimum_sampled_free_bytes':result['minimum_sampled_free_bytes'],'python':platform.python_version(),'packages':{x:importlib.metadata.version(x) for x in ['mini-swe-agent','swebench','jinja2','pydantic','PyYAML']},'unit_tests':'PASS','synthetic_analysis':'PASS','code_hashes':hashes}
    save(ROOT/'environment/FINAL-RUNTIME-PREFLIGHT-02.json',out)
    print(json.dumps({'status':'PASS','generation_calls':0,'archive':health['archive']}))

if __name__=='__main__':main()
