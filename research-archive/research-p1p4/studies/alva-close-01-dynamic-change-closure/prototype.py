"""Research-side dynamic semantic change-closure prototype."""
from __future__ import annotations
import ast,hashlib,json,py_compile,shutil,subprocess,sys
from pathlib import Path

def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def revision(root):
 h=hashlib.sha256()
 for p in sorted(Path(root).glob("*.py")):h.update(p.name.encode()+b"\0"+p.read_bytes()+b"\0")
 return h.hexdigest()
def parse(root):
 out={};imports=[];calls=[];enums={}
 for p in sorted(Path(root).glob("*.py")):
  t=ast.parse(p.read_text(),p.name)
  for n in t.body:
   if isinstance(n,ast.ImportFrom):
    for x in n.names:imports.append((p.stem,n.module,x.name,x.asname or x.name,n.lineno))
   if isinstance(n,ast.ClassDef) and any((isinstance(b,ast.Name) and b.id=="Enum") for b in n.bases):enums[f"{p.stem}.{n.name}"]={x.targets[0].id for x in n.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)}
   if isinstance(n,ast.FunctionDef):
    q=f"{p.stem}.{n.name}";out[q]={"path":p.name,"line":n.lineno,"signature":ast.unparse(n.args),"returns":ast.unparse(n.returns) if n.returns else None,"body":ast.unparse(n)}
    for c in ast.walk(n):
     if isinstance(c,ast.Call):
      target=None
      if isinstance(c.func,ast.Name):target=c.func.id
      elif isinstance(c.func,ast.Attribute) and isinstance(c.func.value,ast.Name):target=f"{c.func.value.id}.{c.func.attr}"
      if target:calls.append((q,target,len(c.args)+len(c.keywords),p.name,c.lineno))
 return out,imports,calls,enums
def ledger(initial,current,expected_revision=None):
 r=revision(current)
 if expected_revision is not None and expected_revision!=r:return {"ok":False,"error":"STALE_LEDGER","current_revision":r}
 ient,iimp,icalls,ienum=parse(initial);cent,cimp,ccalls,cenum=parse(current);obs=[];roots=[]
 def add(kind,source,affected,relation,evidence):
  oid=hashlib.sha256(canonical([kind,source,affected,relation])).hexdigest()[:16];obs.append({"id":oid,"kind":kind,"source_entity":source,"affected_entity":affected,"relation":relation,"status":"OPEN","public_evidence":evidence})
 for q,c in cent.items():
  old=ient.get(q)
  if old and c["signature"]!=old["signature"]:
   roots.append(q)
   node=ast.parse(f"def f({c['signature']}):\n pass").body[0];minimum=len(node.args.args)-len(node.args.defaults);maximum=len(node.args.args)
   for caller,target,arity,path,line in ccalls:
    if target in {q,q.split('.')[1]} and not (minimum<=arity<=maximum):add("CALLER_SIGNATURE",q,caller,f"call arity {arity} must satisfy {minimum}..{maximum}",f"{path}:{line}")
  if old and c["returns"]!=old["returns"]:
   roots.append(q)
   for caller,target,arity,path,line in ccalls:
    if target in {q,q.split('.')[1]} and caller in ient and cent[caller]["body"]==ient[caller]["body"]:add("RETURN_TYPE_PROPAGATION",q,caller,f"return annotation changed from {old['returns']} to {c['returns']}",f"{path}:{line}")
 removed=set(ient)-set(cent);added=set(cent)-set(ient)
 for old in removed:
  same_module=[x for x in added if x.split('.')[0]==old.split('.')[0]]
  if same_module:
   roots.append(old)
   for mod,source,name,alias,line in cimp:
    if f"{source}.{name}"==old:add("IMPORT_INTERFACE",old,mod,f"import still names removed public symbol {name}",f"{mod}.py:{line}")
 for enum,members in cenum.items():
  new=members-ienum.get(enum,set())
  for member in sorted(new):
   roots.append(f"{enum}.{member}")
   needle=f"{enum.split('.')[1]}.{member}"
   for q,c in cent.items():
    if enum.split('.')[1] in c["body"] and needle not in c["body"]:add("ENUM_EXHAUSTIVENESS",f"{enum}.{member}",q,f"consumer references {enum} but not new member {member}",f"{c['path']}:{c['line']}")
 return {"ok":True,"ledger":{"revision":r,"change_root":sorted(set(roots)),"obligations":sorted(obs,key=lambda x:x["id"]),"open_count":len(obs)}}
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout)
 except:return {"status":"ERROR","stderr":p.stderr[-1000:]}
class Host:
 def __init__(self,arm,baseline,work,public,hidden,regression):self.arm=arm;self.initial=Path(baseline);self.root=Path(work);shutil.copytree(baseline,work);self.public=Path(public);self.hidden=Path(hidden);self.regression=Path(regression);self.ledger_events=[]
 @property
 def revision(self):return revision(self.root)
 def tools(self):
  o={"type":"object","additionalProperties":False};r={"type":"string"};p={"type":"string"}
  def t(n,d,props,req):return {"type":"function","name":n,"description":d,"parameters":{**o,"properties":props,"required":req},"strict":True}
  return [t("revision","Current source revision",{},[]),t("read","Read inclusive source lines",{"revision":r,"path":p,"start_line":{"type":"integer"},"end_line":{"type":"integer"}},["revision","path","start_line","end_line"]),t("search","Search source",{"revision":r,"text":{"type":"string"}},["revision","text"]),t("edit_exact","Exact source edit",{"revision":r,"path":p,"old":{"type":"string"},"new":{"type":"string"}},["revision","path","old","new"]),t("check","Syntax/import check",{"revision":r},["revision"]),t("test","Public tests",{"revision":r},["revision"]),t("finish","Finish",{"revision":r},["revision"])]
 def dispatch(self,n,a):
  if n=="revision":return {"ok":True,"revision":self.revision}
  if a.get("revision")!=self.revision:return {"ok":False,"error":{"code":"STALE_REVISION","current_revision":self.revision}}
  if n=="read":
   p=self.root/a["path"]
   if p.parent!=self.root or not p.is_file():return {"ok":False,"error":{"code":"INVALID_PATH"}}
   ls=p.read_text().splitlines();s=a["start_line"];e=a["end_line"]
   if s<1 or e<s or s>len(ls):return {"ok":False,"error":{"code":"INVALID_READ_RANGE","valid_end":len(ls)}}
   e=min(e,len(ls));return {"ok":True,"content":"\n".join(ls[s-1:e]),"actual_range":[s,e],"eof":e==len(ls)}
  if n=="search":return {"ok":True,"matches":[{"path":p.name,"line":i,"text":line} for p in sorted(self.root.glob("*.py")) for i,line in enumerate(p.read_text().splitlines(),1) if a["text"] in line]}
  if n=="edit_exact":
   p=self.root/a["path"]
   if p.parent!=self.root or not p.is_file():return {"ok":False,"accepted_mutation":False,"error":{"code":"INVALID_PATH"}}
   text=p.read_text();count=text.count(a["old"])
   if not a["old"] or count!=1:return {"ok":False,"accepted_mutation":False,"error":{"code":"EXACT_MATCH_COUNT","count":count}}
   p.write_text(text.replace(a["old"],a["new"],1),newline="\n");answer={"ok":True,"accepted_mutation":True,"revision":self.revision,"automatic_check":self._check()}
   if self.arm=="ALVA_CLOSURE":answer["dynamic_change_closure_ledger"]=ledger(self.initial,self.root)["ledger"];self.ledger_events.append(answer["dynamic_change_closure_ledger"])
   return answer
  if n=="check":return {"ok":True,"revision":self.revision,"result":self._check()}
  if n=="test":return {"ok":True,"revision":self.revision,"result":{"public":run(self.public,self.root)}}
  if n=="finish":return {"ok":True,"revision":self.revision}
  return {"ok":False,"error":{"code":"UNKNOWN_TOOL"}}
 def _check(self):
  errs=[]
  for p in self.root.glob("*.py"):
   try:py_compile.compile(str(p),doraise=True)
   except Exception as e:errs.append(str(e)[:500])
  return {"status":"PASS" if not errs else "FAIL","errors":errs}
 def final(self):
  c=self._check();p=run(self.public,self.root);h=run(self.hidden,self.root);r=run(self.regression,self.root);return {"check":c,"public":p,"hidden":h,"regression":r,"final_correct":all(x.get("status")=="PASS" for x in [c,p,h,r])}
