"""Revision-bound ordinary source workflow; no semantic capabilities."""
from __future__ import annotations
from pathlib import Path
from contract_engine import project_check,run_cases,tree_hash
MAX_RESULT_BYTES=8192
SCHEMAS={t['name']:t['parameters'] for t in __import__('provider_contract').TOOLS}
def visible_tree(root):return {p.relative_to(root).as_posix():p.read_text(encoding='utf-8') for p in sorted(root.rglob('*')) if p.is_file() and (p.name=='alva.toml' or (p.suffix=='.alva' and 'src' in p.parts))}
def safe(root,rel):
    if rel!='alva.toml' and not (rel.startswith('src/') and rel.endswith('.alva')):raise ValueError('PATH_NOT_VISIBLE')
    p=(root/rel).resolve()
    if root.resolve() not in p.parents:raise ValueError('PATH_TRAVERSAL')
    return p
def validate(schema,args):
    if not isinstance(args,dict):raise ValueError('MALFORMED_ARGUMENTS')
    props=schema.get('properties',{});req=set(schema.get('required',[]));keys=set(args)
    if keys-set(props) or req-keys:raise ValueError('ARGUMENT_SCHEMA')
def bounded(v):
    import json
    raw=json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    return v if len(raw)<=MAX_RESULT_BYTES else {'ok':False,'error':'RESULT_TRUNCATED','original_bytes':len(raw),'limit':MAX_RESULT_BYTES}
class Dispatcher:
 def __init__(self,root,binary,public_descriptor):
  self.root=Path(root);self.binary=Path(binary);self.public=public_descriptor;self.finished=False;self.calls=set();self.current_check_revision=None;self.current_check_pass=False
 def revision(self):return tree_hash(visible_tree(self.root))
 def _invalidate_check(self):self.current_check_revision=None;self.current_check_pass=False
 def run_check_current(self):
  rev=self.revision();check=project_check(self.binary,self.root);self.current_check_revision=rev;self.current_check_pass=check['status']=='PASS';return {'ok':True,'revision':rev,'check':check}
 def run_public_current(self):
  rev=self.revision()
  if self.current_check_revision!=rev or not self.current_check_pass:return {'ok':False,'error':'CURRENT_CHECK_PASS_REQUIRED','current_revision':rev}
  return {'ok':True,'revision':rev,'verifier':run_cases(visible_tree(self.root),self.public)}
 def call(self,name,args,call_id):
  if self.finished:return {'ok':False,'error':'TERMINATED'}
  if call_id in self.calls:return {'ok':False,'error':'DUPLICATE_CALL_ID'}
  self.calls.add(call_id)
  if name not in SCHEMAS:return {'ok':False,'error':'UNKNOWN_TOOL'}
  try:
   validate(SCHEMAS[name],args)
   if name=='revision':result={'ok':True,'revision':self.revision()}
   elif name=='finish':self.finished=True;result={'ok':True,'terminal':'MODEL_FINISHED','summary':args['summary']}
   else:
    rev=args.get('revision')
    if rev!=self.revision():return {'ok':False,'error':'STALE_REVISION','current_revision':self.revision()}
    if name=='read':
     lines=safe(self.root,args['path']).read_text(encoding='utf-8').splitlines();start=1 if args.get('start_line') is None else args['start_line'];count=100 if args.get('line_count') is None else args['line_count'];chunk=lines[start-1:start-1+count];result={'ok':True,'path':args['path'],'start_line':start,'lines':chunk,'eof':start-1+len(chunk)>=len(lines),'next_start_line':None if start-1+len(chunk)>=len(lines) else start+len(chunk),'revision':rev}
    elif name=='search':
     hits=[]
     for path,text in visible_tree(self.root).items():
      for i,line in enumerate(text.splitlines(),1):
       if args['query'] in line:hits.append({'path':path,'line':i,'text':line})
     result={'ok':True,'hits':hits[:100],'truncated':len(hits)>100,'revision':rev}
    elif name=='edit_exact':
     p=safe(self.root,args['path']);old=p.read_text(encoding='utf-8') if p.exists() else ''
     if args['old']=='' and p.exists():raise ValueError('CREATE_TARGET_EXISTS')
     if args['old']!='' and old.count(args['old'])!=1:raise ValueError('OLD_TEXT_NOT_UNIQUE')
     p.parent.mkdir(parents=True,exist_ok=True);p.write_text(args['new'] if args['old']=='' else old.replace(args['old'],args['new'],1),encoding='utf-8',newline='\n');self._invalidate_check();result={'ok':True,'before_revision':rev,'revision':self.revision()}
    elif name=='check':result=self.run_check_current()
    elif name=='public_verifier':result=self.run_public_current()
   return bounded(result)
  except Exception as e:return {'ok':False,'error':type(e).__name__,'message':str(e)}
