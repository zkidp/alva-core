"""Actual container and official evaluator with synthetic provider turns only."""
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
    # A harmless tracked-source comment is applied and reversed; this is neither
    # a reference patch nor an attempt to solve the excluded issue.
    commands=["git rev-parse HEAD", "git status --porcelain && head -n 5 xarray/core/dataarray.py", "git diff --exit-code", "echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"]
    rs=iter([response(c,f'e2e-{i}') for i,c in enumerate(commands)])
    health=run_slot({**base,'slot_id':'dev-e2e-zero-model-01'},settings,lambda p:(encoded(next(rs)),{'x-request-id':'synthetic'}))
    save(root/'environment/E2E-ZERO-MODEL-HEALTH.json',health)
    print(json.dumps(health))
    if health['status']!='TERMINAL': return 2
    result=json.loads((Path(settings['local_root'])/'dev-e2e-zero-model-01/RESULT.json').read_text())
    assert result['generation_requests']==4 and result['tool_actions']==4
    assert result['terminal']=='Submitted' and result['evaluation']['resolved'] is False
    assert result['evaluation']['status']=='EMPTY_PATCH'
    print('E2E_ZERO_MODEL_PASS')
    return 0

if __name__=='__main__': sys.exit(main())
