from __future__ import annotations
import ast,json
from pathlib import Path
def structure(root):
 funcs={};calls=[]
 for p in sorted(Path(root).glob('*.py')):
  try:n=ast.parse(p.read_text())
  except SyntaxError:return {'parse_ok':False,'functions':{},'calls':[]}
  for x in ast.walk(n):
   if isinstance(x,ast.FunctionDef):funcs[f'{p.name}:{x.name}']=len(x.args.args)
   if isinstance(x,ast.Call):
    name=x.func.id if isinstance(x.func,ast.Name) else x.func.attr if isinstance(x.func,ast.Attribute) else '<other>'
    if name in ('render','public_render','run_all') or name.startswith('step_'):calls.append((p.name,name,len(x.args)))
 return {'parse_ok':True,'functions':funcs,'calls':sorted(calls)}
def mechanical(final,reference):
 a,b=structure(final),structure(reference)
 if not a['parse_ok']:return {'complete':False,'family':'PARSER','missing':['parse']}
 missing=[]
 for k,v in b['functions'].items():
  if a['functions'].get(k)!=v:missing.append('signature:'+k)
 ac=set(a['calls'])
 for x in b['calls']:
  if x not in ac:missing.append('call:'+':'.join(map(str,x)))
 return {'complete':not missing,'family':None if not missing else 'SIGNATURE_OR_CALL_PROPAGATION','missing':missing}
def summaries(root):return [json.loads(p.read_text()) for p in sorted(Path(root).glob('*/summary.json'))]
