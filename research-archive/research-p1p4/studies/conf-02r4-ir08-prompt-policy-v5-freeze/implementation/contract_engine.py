"""Generic deterministic executable case engine for CONF calibration V2."""
from __future__ import annotations
import hashlib, json, re, subprocess, time
from pathlib import Path
from typing import Any

def canonical(v: Any) -> bytes:
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

def sha(data: bytes) -> str: return hashlib.sha256(data).hexdigest()

def tree_hash(tree: dict[str,str]) -> str:
    return sha(b"".join(k.encode()+b"\0"+tree[k].encode()+b"\0" for k in sorted(tree)))

def materialize(tree: dict[str,str], root: Path) -> None:
    for rel,text in tree.items():
        p=(root/rel).resolve()
        if root.resolve() not in p.parents: raise ValueError("path traversal")
        p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding="utf-8",newline="\n")

def tokenize(text: str) -> list[str]:
    return re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+', re.sub(r';;[^\n]*','',text))

def parse_many(text: str) -> list[Any]:
    toks=tokenize(text); pos=0
    def one():
        nonlocal pos
        if pos>=len(toks): raise ValueError("unexpected EOF")
        t=toks[pos]; pos+=1
        if t=='(':
            out=[]
            while pos<len(toks) and toks[pos]!=')': out.append(one())
            if pos>=len(toks): raise ValueError("unclosed list")
            pos+=1; return out
        if t==')': raise ValueError("unexpected close")
        if t.startswith('"'): return json.loads(t)
        try:return int(t)
        except ValueError:return t
    out=[]
    while pos<len(toks): out.append(one())
    return out

def functions(tree: dict[str,str]) -> dict[str,dict[str,Any]]:
    out={}
    for rel,text in tree.items():
        if not rel.endswith('.alva'): continue
        for top in parse_many(text):
            if not isinstance(top,list) or not top or top[0]!='module': continue
            module=next(x[1] for x in top if isinstance(x,list) and x and x[0]=='name')
            for node in top:
                if not isinstance(node,list) or not node or node[0]!='fn': continue
                name=node[1]; params=[]; body=None
                for part in node[2:]:
                    if isinstance(part,list) and part:
                        if part[0]=='params': params=[p[1] for p in part[1:] if isinstance(p,list) and p and p[0]=='param']
                        if part[0]=='body' and len(part)==2: body=part[1]
                if body is None: raise ValueError(f"missing body {module}.{name}")
                out[f"{module}.{name}"]={'module':module,'name':name,'params':params,'body':body}
    return out

def evaluate(tree: dict[str,str], entrypoint: str, inputs: list[int]) -> int|bool:
    fs=functions(tree)
    def call(name,args,module):
        full=name if '.' in name else module+'.'+name
        f=fs[full]
        if len(args)!=len(f['params']): raise ValueError("arity")
        return ev(f['body'],dict(zip(f['params'],args)),f['module'])
    def ev(x,env,module):
        if isinstance(x,(int,bool)): return x
        if not isinstance(x,list) or not x: raise ValueError("bad expression")
        op=x[0]
        if op=='int': return int(x[1])
        if op=='bool': return x[1]=='true'
        if op=='ref': return env[x[1]]
        if op=='call': return call(x[1],[ev(a,env,module) for a in x[2:]],module)
        if op=='if': return ev(x[2],env,module) if ev(x[1],env,module) else ev(x[3],env,module)
        vals=[ev(a,env,module) for a in x[1:]]
        if op=='+': return vals[0]+vals[1]
        if op=='-': return vals[0]-vals[1]
        if op=='*': return vals[0]*vals[1]
        if op=='/': return vals[0]//vals[1]
        if op=='==': return vals[0]==vals[1]
        if op=='<': return vals[0]<vals[1]
        if op=='<=': return vals[0]<=vals[1]
        if op=='>': return vals[0]>vals[1]
        if op=='>=': return vals[0]>=vals[1]
        raise ValueError(f"unsupported expression {op}")
    return call(entrypoint,inputs,entrypoint.rsplit('.',1)[0])

def run_cases(tree:dict[str,str], descriptor:dict[str,Any]) -> dict[str,Any]:
    if set(descriptor)!={'schema','cases','normalization','timeout_ms','error_rule'}: raise ValueError("descriptor schema")
    if descriptor['schema']!='alva.conf.cal2.cases.v1' or descriptor['normalization']!='CANONICAL_JSON_SCALAR': raise ValueError("descriptor contract")
    rows=[];deadline=time.monotonic()+descriptor['timeout_ms']/1000
    for c in descriptor['cases']:
        if time.monotonic()>deadline:
            rows.append({'case_id':c.get('case_id'),'passed':False,'observed':None,'expected':c.get('expected_value'),'error':'TIMEOUT'});continue
        if set(c)!={'case_id','entrypoint','input','expected_relation','expected_value'} or c['expected_relation']!='EQUALS': raise ValueError("case schema")
        try: observed=evaluate(tree,c['entrypoint'],c['input']); passed=observed==c['expected_value']; error=None
        except Exception as exc: observed=None; passed=False; error=type(exc).__name__
        rows.append({'case_id':c['case_id'],'passed':passed,'observed':observed,'expected':c['expected_value'],'error':error})
    body={'schema':'alva.conf.cal2.case-result.v1','status':'PASS' if all(x['passed'] for x in rows) else 'FAIL','cases':rows}
    body['result_sha256']=sha(canonical(body)); return body

def project_check(binary:Path,project:Path,timeout_ms:int=20000)->dict[str,Any]:
    try:
        p=subprocess.run([str(binary),'project','check',str(project/'alva.toml'),'--json'],capture_output=True,text=True,timeout=timeout_ms/1000)
        return {'status':'PASS' if p.returncode==0 else 'FAIL','returncode':p.returncode,'stdout':p.stdout[-8000:],'stderr':p.stderr[-8000:]}
    except subprocess.TimeoutExpired:return {'status':'FAIL','returncode':None,'error':'TIMEOUT'}
