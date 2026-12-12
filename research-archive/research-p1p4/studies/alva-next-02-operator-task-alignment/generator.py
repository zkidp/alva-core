"""Outcome-independent operator-aligned task generator."""
from __future__ import annotations
import hashlib,json,shutil,sys
from pathlib import Path
REGIMES={'R1':{'affected_sites':4,'modules':2},'R2':{'affected_sites':7,'modules':4},'R3':{'affected_sites':10,'modules':6},'R4':{'affected_sites':15,'modules':8}}
LANES=['RENAME_ENTITY_SAFE','CHANGE_SIGNATURE','ENUM_VARIANT_EVOLVE']
LABELS=['orders','billing','routing','storage','jobs','access','events','pricing','records','limits','plans','mail','queues','devices','regions','notices']
def write(p,s):Path(p).write_text(s,encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tree_sha(root):
 h=hashlib.sha256()
 for p in sorted(Path(root).glob('*.py')):h.update(p.name.encode()+b'\0'+p.read_bytes()+b'\0')
 return h.hexdigest()
def common_regression():
 return """import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\nchecks=[]\ndef c(i,x):checks.append({'id':i,'status':'PASS' if x else 'FAIL'})\ntry:\n import unrelated\n c('R1',unrelated.normalize_record(' X ')== 'unrelated:X')\nexcept Exception:c('R1',False)\nprint(json.dumps({'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','checks':checks},sort_keys=True))\n"""
def verifier(lane,count,label,hidden=False):
 pre="import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\nchecks=[]\ndef c(i,x):checks.append({'id':i,'status':'PASS' if x else 'FAIL'})\ntry:\n"
 if lane=='RENAME_ENTITY_SAFE':
  body=" import domain,api,unrelated\n c('P1',hasattr(domain,'canonicalize_record') and not hasattr(domain,'normalize_record'))\n c('P2',api.run_all(' X ')==['x']*%d)\n c('P3',unrelated.normalize_record(' X ')=='unrelated:X')\n"%count
 elif lane=='CHANGE_SIGNATURE':
  body=" import api\n c('P1',api.run_all(' X ','tenant-%s')==['x:tenant-%s']*%d)\n"%(label,label,count)
 else:
  body=" import api,status\n c('P1','PAUSED' in status.State.__members__)\n c('P2',api.run_all(status.State.PAUSED)==['PAUSED:%s']*%d)\n"%(label,count)
 if hidden:
  if lane=='RENAME_ENTITY_SAFE':body += " c('H1',api.run_all(' AbC ')==['abc']*%d)\n"%count
  elif lane=='CHANGE_SIGNATURE':body += " c('H1',api.run_all(' AbC ','z')==['abc:z']*%d)\n"%count
  else:body += " c('H1',api.run_all(status.State.READY)==['READY']*%d and api.run_all(status.State.DONE)==['DONE']*%d)\n"%(count,count)
 return pre+body+"except Exception:\n c('EXCEPTION',False)\nprint(json.dumps({'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','checks':checks},sort_keys=True))\n"
def make_sources(lane,cfg,label,reference=False):
 # One consumer function per mechanically affected reference/match/call site.
 sites=cfg['affected_sites']-1;mods=cfg['modules'];files={'unrelated.py':"def normalize_record(value: str) -> str:\n    return 'unrelated:' + value.strip()\n"};checks=[]
 if lane=='RENAME_ENTITY_SAFE':
  old='normalize_record';new='canonicalize_record';decl=new if reference else old
  files['domain.py']=f"def {decl}(value: str) -> str:\n    return value.strip().lower()\n";checks.append({'path':'domain.py','required':f'def {new}('})
  for m in range(1,mods):
   aliases=[i for i in range(sites) if i%(mods-1)==m-1];imp=new if reference else old;alias=f'norm_{m}'
   text=f"from domain import {imp} as {alias}\n\n"+''.join(f"def use_{i}(value: str) -> str:\n    return {alias}(value)\n\n" for i in aliases)
   files[f'consumer{m}.py']=text
   for i in aliases:checks.append({'path':f'consumer{m}.py','required':f'from domain import {new} as {alias}'})
  imports='\n'.join(f"from consumer{m} import "+', '.join(f'use_{i}' for i in range(sites) if i%(mods-1)==m-1) for m in range(1,mods))
  files['api.py']=imports+"\n\ndef run_all(value: str) -> list[str]:\n    return ["+', '.join(f'use_{i}(value)' for i in range(sites))+"]\n"
  task=f"Rename the stable public entity domain.{old} to domain.{new}. Update every true import/reference, including aliases, while leaving unrelated.normalize_record unchanged. Preserve behavior."
 elif lane=='CHANGE_SIGNATURE':
  params=', tenant: str' if reference else '';call=', tenant' if reference else ''
  files['domain.py']=f"def transform(value: str{params}) -> str:\n    return value.strip().lower()"+(" + ':' + tenant" if reference else "")+"\n";checks.append({'path':'domain.py','required':'def transform(value: str, tenant: str)'})
  for m in range(1,mods):
   ids=[i for i in range(sites) if i%(mods-1)==m-1];text="from domain import transform\n\n"+''.join(f"def use_{i}(value: str{params}) -> str:\n    return transform(value{call})\n\n" for i in ids);files[f'consumer{m}.py']=text
   for i in ids:checks.append({'path':f'consumer{m}.py','required':f'def use_{i}(value: str, tenant: str)'})
  imports='\n'.join(f"from consumer{m} import "+', '.join(f'use_{i}' for i in range(sites) if i%(mods-1)==m-1) for m in range(1,mods));files['api.py']=imports+f"\n\ndef run_all(value: str{params}) -> list[str]:\n    return ["+', '.join(f'use_{i}(value{call})' for i in range(sites))+"]\n";checks.append({'path':'api.py','required':'def run_all(value: str, tenant: str)'})
  task="Change domain.transform to require a tenant string and return normalized input followed by ':' and tenant. Propagate the caller-provided tenant through every consumer and api.run_all; each layer must accept and pass its own tenant argument."
 else:
  variant="\n    PAUSED = 'paused'" if reference else ''
  files['status.py']="from enum import Enum\n\nclass State(Enum):\n    READY = 'ready'\n    DONE = 'done'"+variant+"\n";checks.append({'path':'status.py','required':"PAUSED = 'paused'"})
  for m in range(1,mods):
   ids=[i for i in range(sites) if i%(mods-1)==m-1];parts=["from status import State\n\n"]
   for i in ids:
    extra=f"    if state is State.PAUSED:\n        return 'PAUSED:{label}'\n" if reference else ''
    parts.append(f"def render_{i}(state: State) -> str:\n    if state is State.READY:\n        return 'READY'\n    if state is State.DONE:\n        return 'DONE'\n{extra}    raise ValueError(state)\n\n");checks.append({'path':f'consumer{m}.py','required':f"return 'PAUSED:{label}'"})
   files[f'consumer{m}.py']=''.join(parts)
  imports='\n'.join(f"from consumer{m} import "+', '.join(f'render_{i}' for i in range(sites) if i%(mods-1)==m-1) for m in range(1,mods));files['api.py']=imports+"\n\ndef run_all(state) -> list[str]:\n    return ["+', '.join(f'render_{i}(state)' for i in range(sites))+"]\n"
  task=f"Add State.PAUSED = 'paused'. Every exhaustive consumer must handle it by returning 'PAUSED:{label}'. Preserve READY and DONE behavior."
 return files,task,checks,sites+1
def build_task(root,lane,regime,index,phase):
 cfg=REGIMES[regime];label=LABELS[(index+(0 if phase=='A' else 8))%len(LABELS)];tid=f"N2-{phase}-{lane.split('_')[0]}-{regime}-{index+1:02}";t=Path(root)/tid;(t/'baseline').mkdir(parents=True);(t/'reference').mkdir();base,task,checks,count=make_sources(lane,cfg,label,False);ref,_,_,_=make_sources(lane,cfg,label,True)
 for n,x in base.items():write(t/'baseline'/n,x)
 for n,x in ref.items():write(t/'reference'/n,x)
 write(t/'PUBLIC-TASK.txt',task+'\n');write(t/'PUBLIC.py',verifier(lane,cfg['affected_sites']-1,label,False));write(t/'HIDDEN.py',verifier(lane,cfg['affected_sites']-1,label,True));write(t/'REGRESSION.py',common_regression())
 return {'id':tid,'phase':phase,'lane':lane,'regime':regime,'task_index':index+1,'program_change_family':f'{label}-{lane.lower()}','parameters':cfg,'operator_opportunity_count':count,'mechanical_sites':checks,'initial_tree_sha256':tree_sha(t/'baseline'),'reference_tree_sha256':tree_sha(t/'reference'),'task_sha256':sha(t/'PUBLIC-TASK.txt'),'public_sha256':sha(t/'PUBLIC.py'),'hidden_sha256':sha(t/'HIDDEN.py'),'regression_sha256':sha(t/'REGRESSION.py')}
def build_stage_a(root):
 root=Path(root);shutil.rmtree(root,ignore_errors=True);root.mkdir(parents=True);return [build_task(root,l,r,i,'A') for r in REGIMES for l in LANES for i in range(4)]
def build_stage_b(root,selections):
 root=Path(root);root.mkdir(parents=True,exist_ok=True);return [build_task(root,l,r,i,'B') for l,r in selections.items() for i in range(8)]
