from __future__ import annotations
import ast,json
from pathlib import Path
def tree(root):
 out={}
 for p in sorted(Path(root).glob('*.py')):
  try:n=ast.parse(p.read_text())
  except SyntaxError:return {'parse_ok':False,'functions':{},'calls':[]}
  for x in ast.walk(n):
   if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)):out[f'{p.name}:{x.name}']=len(x.args.args)
 calls=[]
 for p in sorted(Path(root).glob('*.py')):
  try:n=ast.parse(p.read_text())
  except SyntaxError:continue
  for x in ast.walk(n):
   if isinstance(x,ast.Call):
    name=x.func.id if isinstance(x.func,ast.Name) else x.func.attr if isinstance(x.func,ast.Attribute) else '<other>'
    if name=='quote' or name.startswith('branch_'):calls.append({'path':p.name,'callee':name,'arity':len(x.args)})
 return {'parse_ok':True,'functions':out,'calls':calls}
def mechanical(final,reference):
 a,b=tree(final),tree(reference)
 if not a['parse_ok']:return {'complete':False,'failure_family':'PARSER','missing_relations':['parse']}
 missing=[]
 for k,v in b['functions'].items():
  if a['functions'].get(k)!=v:missing.append('signature:'+k)
 ac={(x['path'],x['callee'],x['arity']) for x in a['calls']};bc={(x['path'],x['callee'],x['arity']) for x in b['calls']}
 for x in sorted(bc-ac):missing.append('call:'+':'.join(map(str,x)))
 return {'complete':not missing,'failure_family':None if not missing else 'SIGNATURE_OR_CALL_PROPAGATION','missing_relations':missing,'reference_relation_count':len(b['functions'])+len(bc)}
def load_summaries(root):return [json.loads(p.read_text()) for p in sorted(Path(root).glob('*/summary.json'))]
