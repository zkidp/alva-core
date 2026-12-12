#!/usr/bin/env python3
"""Frozen targeted, malformed, and unrelated-valid mutation generator."""
from __future__ import annotations
import argparse,json,re,shutil
from pathlib import Path

def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);p.add_argument('--transform',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();t=json.loads(a.transform.read_text(encoding='utf-8'))
    variants={'WV-OBL-002':'targeted_structural_contract','WV-OBL-003':'targeted_behavior','MALFORMED-01':'malformed','UNRELATED-01':'unrelated_valid'}
    for name in variants:shutil.copytree(a.reference,a.output/name)
    logic=a.output/'WV-OBL-002/src/logic.alva';text=logic.read_text(encoding='utf-8')
    if text.count('(pre (>= (ref x) (int 0)))')!=1:raise SystemExit('HOLD_STRUCTURAL_MUTATION_TARGET_INVALID')
    logic.write_text(text.replace('(pre (>= (ref x) (int 0)))','(pre (>= (ref x) (int -1)))',1),encoding='utf-8',newline='\n')
    module=t['behavior_source'].split('.')[-2];path=a.output/f'WV-OBL-003/src/{module}.alva';text=path.read_text(encoding='utf-8')
    matches=list(re.finditer(r'\(int (-?\d+)\)',text));target=next((m for m in matches if int(m.group(1))!=0),None)
    if not target:raise SystemExit('HOLD_BEHAVIOR_MUTATION_TARGET_INVALID')
    value=int(target.group(1));text=text[:target.start()]+f'(int {value+1})'+text[target.end():];path.write_text(text,encoding='utf-8',newline='\n')
    malformed=a.output/'MALFORMED-01/src/app.alva';malformed.write_text(malformed.read_text(encoding='utf-8')[:-2],encoding='utf-8',newline='\n')
    unrelated=a.output/'UNRELATED-01/src/app.alva';unrelated.write_text(unrelated.read_text(encoding='utf-8').replace('(version "0.1.0")','(version "0.1.1")',1),encoding='utf-8',newline='\n')
    (a.output/'MUTATION-MANIFEST.json').write_text(json.dumps({'schema_version':'alva-v2-mutation-set-v2','variants':variants},indent=2)+'\n',encoding='utf-8',newline='\n');return 0
if __name__=='__main__':raise SystemExit(main())
