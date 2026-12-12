#!/usr/bin/env python3
"""Normalized structural fingerprint and exclusion gate."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path

def fingerprint(project:Path)->str:
    chunks=[]
    for path in sorted((project/'src').glob('*.alva')):
        text=re.sub(r'"(?:[^"\\]|\\.)*"','"STR"',path.read_text(encoding='utf-8'))
        text=re.sub(r'\b\d+\b','NUM',text);text=re.sub(r'\s+',' ',text).strip();chunks.append(text)
    return hashlib.sha256('\n'.join(chunks).encode()).hexdigest()
def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--excluded',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();fp=fingerprint(a.project)
    excluded=set(json.loads(a.excluded.read_text()).get('fingerprints',[])) if a.excluded else set();status='EXCLUDED' if fp in excluded else 'NOVEL'
    a.output.write_text(json.dumps({'schema_version':'alva-v2-structural-fingerprint-v1','fingerprint':fp,'status':status},indent=2)+'\n',encoding='utf-8',newline='\n');return 2 if status=='EXCLUDED' else 0
if __name__=='__main__':raise SystemExit(main())
