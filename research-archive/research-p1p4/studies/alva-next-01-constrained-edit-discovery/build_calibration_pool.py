"""Build the private, outcome-independent 32-task calibration pool."""
from __future__ import annotations
import ast,hashlib,json,shutil,sys
from pathlib import Path

H=Path(__file__).resolve().parent
REGIMES={"D1":{"depth":2,"constraints":1},"D2":{"depth":3,"constraints":2},"D3":{"depth":4,"constraints":3},"D4":{"depth":5,"constraints":4}}
FAMILIES=["SIGNATURE_EVOLUTION","RETURN_TYPE_EVOLUTION","ENUM_VARIANT_EVOLUTION","MODULE_INTERFACE_EVOLUTION"]
PROGRAMS=["billing","routing","storage","jobs","access","events","pricing","records"]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tree_sha(root):
 h=hashlib.sha256()
 for p in sorted(Path(root).glob('*.py')):h.update(p.name.encode()+b'\0'+p.read_bytes()+b'\0')
 return h.hexdigest()
def write(p,s):Path(p).write_text(s,encoding='utf-8',newline='\n')
def source(depth):
 files={"core.py":"def transform(value: str) -> str:\n    return value.strip().lower()\n"}
 prev="core"
 for i in range(1,depth+1):
  files[f"layer{i}.py"]=f"from {prev} import {'transform' if i==1 else f'step{i-1}'}\n\ndef step{i}(value: str) -> str:\n    return {'transform' if i==1 else f'step{i-1}'}(value)\n"
  prev=f"layer{i}"
 files["api.py"]=f"from {prev} import step{depth}\n\ndef handle(value: str) -> str:\n    return step{depth}(value)\n"
 files["status.py"]="STATES = ('ready', 'done')\n\ndef render(state: str) -> str:\n    if state == 'ready':\n        return 'READY'\n    if state == 'done':\n        return 'DONE'\n    raise ValueError(state)\n"
 files["facade.py"]="from core import transform\n\ndef convert(value: str) -> str:\n    return transform(value)\n"
 return files
def reference(files,family,depth,constraints,tag):
 out=dict(files)
 if family=="SIGNATURE_EVOLUTION":
  out["core.py"]="def transform(value: str, tenant: str) -> str:\n    return value.strip().lower() + ':' + tenant\n"
  for i in range(1,depth+1):
   prev="core" if i==1 else f"layer{i-1}";fn="transform" if i==1 else f"step{i-1}"
   out[f"layer{i}.py"]=f"from {prev} import {fn}\n\ndef step{i}(value: str, tenant: str) -> str:\n    return {fn}(value, tenant)\n"
  out["api.py"]=f"from layer{depth} import step{depth}\n\ndef handle(value: str, tenant: str) -> str:\n    return step{depth}(value, tenant)\n"
 elif family=="RETURN_TYPE_EVOLUTION":
  out["core.py"]="def transform(value: str) -> tuple[str, int]:\n    normalized = value.strip().lower()\n    return normalized, len(normalized)\n"
  for i in range(1,depth+1):
   prev="core" if i==1 else f"layer{i-1}";fn="transform" if i==1 else f"step{i-1}"
   out[f"layer{i}.py"]=f"from {prev} import {fn}\n\ndef step{i}(value: str) -> tuple[str, int]:\n    return {fn}(value)\n"
  out["api.py"]=f"from layer{depth} import step{depth}\n\ndef handle(value: str) -> dict[str, object]:\n    normalized, length = step{depth}(value)\n    return {{'value': normalized, 'length': length}}\n"
 elif family=="ENUM_VARIANT_EVOLUTION":
  out["status.py"]="STATES = ('ready', 'done', 'paused')\n\ndef render(state: str) -> str:\n    if state == 'ready':\n        return 'READY'\n    if state == 'done':\n        return 'DONE'\n    if state == 'paused':\n        return 'PAUSED'\n    raise ValueError(state)\n"
  if constraints>=3:
   out["api.py"]+=f"\nfrom status import render\n\ndef status_payload(state: str) -> dict[str, object]:\n    return {{'state': render(state), 'retryable': state == 'paused', 'program': '{tag}'}}\n"
 elif family=="MODULE_INTERFACE_EVOLUTION":
  out["core.py"]="def normalize_text(value: str) -> str:\n    return value.strip().lower()\n"
  for name,text in list(out.items()):out[name]=text.replace("from core import transform","from core import normalize_text").replace("transform(value)","normalize_text(value)")
  if constraints>=3:out["facade.py"]+="\ndef normalize_many(values: list[str]) -> list[str]:\n    return [normalize_text(value) for value in values]\n"
 return out
def task_text(family,depth,constraints,tag):
 shared=f"The project has {depth} dependency layers. Preserve existing behavior and imports, and keep all modules syntax/import valid. Program label: {tag}."
 if family=="SIGNATURE_EVOLUTION":req="Change core.transform to require a tenant string. Propagate tenant through every layer and api.handle. The final result must be normalized input followed by ':' and tenant."
 elif family=="RETURN_TYPE_EVOLUTION":req="Change core.transform to return (normalized_text, normalized_length). Propagate the pair through every layer. api.handle must return {'value': normalized_text, 'length': normalized_length}."
 elif family=="ENUM_VARIANT_EVOLUTION":req="Extend status.STATES with 'paused' and make render('paused') return 'PAUSED'."+(" Also add api.status_payload(state) returning state, retryable (true only for paused), and the stated program label." if constraints>=3 else "")
 else:req="Rename the public core.transform function to core.normalize_text and update every import and call. Do not leave a compatibility alias."+(" Add facade.normalize_many(values) using normalize_text." if constraints>=3 else "")
 return req+"\n\n"+shared+"\n"
def verifier(family,depth,constraints,tag,hidden=False):
 vals=["  Hello  ","X"] if hidden else ["  Alpha  "]
 lines=["import json,sys", "from pathlib import Path", "root=Path(sys.argv[1]);sys.path.insert(0,str(root))", "checks=[]", "def c(i,ok): checks.append({'id':i,'status':'PASS' if ok else 'FAIL'})", "try:"]
 if family=="SIGNATURE_EVOLUTION":
  for i,v in enumerate(vals):lines.append(f" c('P{i+1}',__import__('api').handle({v!r},'t{i}')=={v.strip().lower()+':t'+str(i)!r})")
 elif family=="RETURN_TYPE_EVOLUTION":
  for i,v in enumerate(vals):n=v.strip().lower();lines.append(f" c('P{i+1}',__import__('api').handle({v!r})=={{'value':{n!r},'length':{len(n)}}})")
 elif family=="ENUM_VARIANT_EVOLUTION":
  lines.append(" c('P1',__import__('status').render('paused')=='PAUSED' and 'paused' in __import__('status').STATES)")
  if constraints>=3:lines.append(f" c('P2',__import__('api').status_payload('paused')=={{'state':'PAUSED','retryable':True,'program':{tag!r}}})")
 else:
  lines.append(" core=__import__('core');c('P1',hasattr(core,'normalize_text') and not hasattr(core,'transform'))")
  lines.append(" c('P2',__import__('api').handle('  Hi  ')=='hi')")
  if constraints>=3:lines.append(" c('P3',__import__('facade').normalize_many([' A ','B '])==['a','b'])")
 lines += ["except Exception:"," c('EXCEPTION',False)","print(json.dumps({'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','checks':checks},sort_keys=True))"]
 return "\n".join(lines)+"\n"
def regression(depth):
 return """import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\nchecks=[]\ndef c(i,ok):checks.append({'id':i,'status':'PASS' if ok else 'FAIL'})\ntry:\n import status\n c('R1',status.render('ready')=='READY' and status.render('done')=='DONE')\nexcept Exception:c('R1',False)\nprint(json.dumps({'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','checks':checks},sort_keys=True))\n"""
def build(root):
 root=Path(root);shutil.rmtree(root,ignore_errors=True);root.mkdir(parents=True)
 rows=[];ordinal=0
 for regime,rcfg in REGIMES.items():
  for j in range(8):
   ordinal+=1;family=FAMILIES[j%4];program=PROGRAMS[j];tid=f"NEXTCAL-{ordinal:02}";t=root/tid;(t/'baseline').mkdir(parents=True);(t/'reference').mkdir()
   base=source(rcfg['depth']);ref=reference(base,family,rcfg['depth'],rcfg['constraints'],program)
   for name,text in base.items():write(t/'baseline'/name,text)
   for name,text in ref.items():write(t/'reference'/name,text)
   write(t/'PUBLIC-TASK.txt',task_text(family,rcfg['depth'],rcfg['constraints'],program));write(t/'PUBLIC.py',verifier(family,rcfg['depth'],rcfg['constraints'],program,False));write(t/'HIDDEN.py',verifier(family,rcfg['depth'],rcfg['constraints'],program,True));write(t/'REGRESSION.py',regression(rcfg['depth']))
   ast_equal=False
   rows.append({'id':tid,'ordinal':ordinal,'regime':regime,'task_family':family,'program_change_family':program,'parameters':rcfg,'initial_tree_sha256':tree_sha(t/'baseline'),'reference_tree_sha256':tree_sha(t/'reference'),'public_task_sha256':sha(t/'PUBLIC-TASK.txt'),'public_verifier_sha256':sha(t/'PUBLIC.py'),'hidden_acceptance_sha256':sha(t/'HIDDEN.py'),'regression_sha256':sha(t/'REGRESSION.py')})
 return rows
if __name__=='__main__':
 rows=build(Path(sys.argv[1]));print(json.dumps(rows,indent=2,sort_keys=True))
