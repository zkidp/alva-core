"""Development-only actual Docker edges and malformed-patch evaluation."""
import json
from pathlib import Path
import sys
from run_transfer import run_slot
from test_runtime import response
from transfer_runtime import encoded, save

def main():
    root=Path(__file__).resolve().parents[1]
    settings=json.loads((root/'protocol/DEVELOPMENT-SETTINGS.json').read_text())
    base=json.loads((root/'protocol/SMOKE-SCHEDULE.json').read_text())[0]
    commands=["sed -i '1i# ALVA zero-model reversible canary' xarray/core/dataarray.py && git diff --stat", "git restore -- xarray/core/dataarray.py && git diff --exit-code", "sleep 3", "echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT && echo THIS_IS_NOT_A_PATCH"]
    settings['limits']={**settings['limits'],'command_timeout':1}
    rs=iter([response(c,f'edge-{i}') for i,c in enumerate(commands)])
    health=run_slot({**base,'slot_id':'dev-e2e-zero-model-02','arm':'Compact'},settings,lambda p:(encoded(next(rs)),{'x-request-id':'synthetic'}))
    result=json.loads((Path(settings['local_root'])/'dev-e2e-zero-model-02/RESULT.json').read_text())
    assert health['status']=='TERMINAL',health
    assert result['evaluation']['status']=='PATCH_APPLY_FAILED',result['evaluation']['status']
    assert result['safety']['timeouts']==1,result['safety']
    assert result['tool_actions']==4
    save(root/'environment/E2E-ZERO-MODEL-EDGES.json',{'status':'PASS','generation_calls':0,'synthetic_requests':4,'reversible_mutation':True,'timeout_delivered_to_next_request':True,'malformed_patch_ordinary_failure':True,'archive':health['archive']})
    print('E2E_ZERO_MODEL_EDGES_PASS')

if __name__=='__main__': main()
