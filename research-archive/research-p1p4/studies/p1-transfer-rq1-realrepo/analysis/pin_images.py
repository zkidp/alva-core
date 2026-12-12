"""Resolve immutable image descriptors, no Docker layer download/model calls."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

def main():
    root=Path(__file__).resolve().parents[1]
    tasks=json.loads((root/'population/QUALIFIED-POPULATION.json').read_text())['tasks']
    rows=[]
    for t in tasks:
        tag='swebench/sweb.eval.x86_64.'+t['instance_id'].replace('__','_1776_').lower()+':latest'
        p=subprocess.run(['docker','manifest','inspect','--verbose',tag],capture_output=True,timeout=180)
        if p.returncode: raise RuntimeError('IMAGE_DESCRIPTOR_UNAVAILABLE:'+t['instance_id'])
        value=json.loads(p.stdout)
        items=value if isinstance(value,list) else [value]
        matches=[i for i in items if i.get('Descriptor',{}).get('platform',{}).get('architecture')=='amd64' and i['Descriptor']['platform'].get('os')=='linux']
        if len(matches)!=1: raise RuntimeError('IMAGE_PLATFORM_AMBIGUOUS:'+t['instance_id'])
        descriptor=matches[0]['Descriptor']; digest=descriptor['digest']
        rows.append({'instance_id':t['instance_id'],'tag':tag,'digest':digest,'reference':tag.rsplit(':',1)[0]+'@'+digest,'descriptor':descriptor,'manifest_inspection_sha256':hashlib.sha256(p.stdout).hexdigest()})
    result={'status':'PASS','platform':'linux/amd64','images':rows,'python':platform.python_version(),'generation_calls':0}
    destination=root/'environment/FORMAL-IMAGE-CANDIDATES.json'; destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','images':len(rows)}))

if __name__=='__main__': main()
