"""Freeze smoke inputs before any smoke outcome; no provider calls."""
import json
from pathlib import Path
import sys
from transfer_runtime import LIMITS, save

ROOT=Path(__file__).resolve().parents[1]

def main():
    u=json.loads((ROOT/'population/CANDIDATE-UNIVERSE.json').read_text())
    q=json.loads((ROOT/'population/QUALIFIED-POPULATION.json').read_text())
    formal={t['instance_id'] for t in q['tasks']}
    excluded=[c for c in u['candidates'] if c['repo']=='pydata/xarray' and c['instance_id'] not in formal][:2]
    assert len(excluded)==2
    slots=[]
    for i,c in enumerate(excluded):
        for provider in ['openai','deepseek']:
            for arm in (['Normal','Compact'] if i==0 else ['Compact','Normal']):
                slots.append({'slot_id':f'dev-smoke-{len(slots)+1:02d}','phase':'NON_SCIENTIFIC_DEVELOPMENT','provider':provider,'arm':arm,**c})
    settings={'mini_repo':'/srv/alva/execution/p1-transfer/mini-swe-agent','swe_repo':'/srv/alva/execution/p1-transfer/swe-bench','dataset':'/mnt/alva-nas/alva/p1-transfer/artifacts/SWE-bench-Verified-c104f840cc67f8b6eec6f759ebc8b2693d585d4a.json','docker_root':'/var/lib/docker','local_root':'/srv/alva/execution/p1-transfer/slot-evidence','nas_root':'/mnt/alva-nas/alva/p1-transfer/raw','limits':LIMITS}
    for name,value in [('SMOKE-SCHEDULE.json',slots),('DEVELOPMENT-SETTINGS.json',settings)]:
        p=ROOT/'protocol'/name
        if p.exists(): assert json.loads(p.read_text())==value
        else: save(p,value)
    print(json.dumps({'slots':len(slots),'excluded_tasks':[c['instance_id'] for c in excluded],'provider_calls':0}))

if __name__=='__main__': main()
