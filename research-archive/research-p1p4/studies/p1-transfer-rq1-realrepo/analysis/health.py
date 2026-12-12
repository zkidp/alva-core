"""Outcome-blind execution health: no correctness, token, or arm effects."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

def inspect(schedule, settings):
    rows=[]
    for slot in schedule:
        root=Path(settings['local_root'])/slot['slot_id']
        result=root/'RESULT.json'
        state='NOT_STARTED'
        if root.exists(): state='ACTIVE_OR_INTERRUPTED'
        if result.exists(): state=json.loads(result.read_text())['status']
        manifest=root/'ARCHIVE-MANIFEST.json'
        nas=Path(settings['nas_root'])/slot['slot_id']
        verified=False
        if manifest.exists() and (nas/'ARCHIVE-MANIFEST.json').exists():
            verified=manifest.read_bytes()==(nas/'ARCHIVE-MANIFEST.json').read_bytes()
            for item in json.loads(manifest.read_text()):
                p=nas/item['path']
                if not p.is_file() or p.stat().st_size!=item['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:
                    verified=False; break
        rows.append({'slot_id':slot['slot_id'],'state':state,'request_files':len(list((root/'provider').glob('request-???-sent.json'))),'nas_verified':verified})
    return {'slots':rows,'local_free_bytes':shutil.disk_usage(settings['docker_root']).free,'nas_free_bytes':shutil.disk_usage(settings['nas_root']).free}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--schedule',type=Path,required=True);p.add_argument('--settings',type=Path,required=True)
    a=p.parse_args();print(json.dumps(inspect(json.loads(a.schedule.read_text()),json.loads(a.settings.read_text()))))
