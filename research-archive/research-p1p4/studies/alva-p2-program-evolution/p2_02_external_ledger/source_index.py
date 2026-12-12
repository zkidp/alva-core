from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass
from pathlib import Path
from .source_revision import manifest_modules, canonical_json, sha

@dataclass(frozen=True)
class Symbol:
    path:str; module:str; name:str; qualified_name:str; signature:str; body:str; calls:tuple[str,...]; exported:bool
    def fingerprint(self): return sha(canonical_json({"qualified_name":self.qualified_name,"signature":self.signature,"body":normalize(self.body),"calls":self.calls,"exported":self.exported}))
def normalize(s): return re.sub(r"\s+"," ",s).strip()
def balanced_form(text,start):
    depth=0; quoted=False; esc=False
    for i in range(start,len(text)):
        c=text[i]
        if quoted:
            if esc: esc=False
            elif c=="\\": esc=True
            elif c=='"': quoted=False
        elif c=='"': quoted=True
        elif c=='(': depth+=1
        elif c==')':
            depth-=1
            if depth==0:return text[start:i+1]
    return text[start:]
class SourceIndex:
    def __init__(self,root:Path):
        self.root=root; self.symbols={}; self.modules={}; self.callers={}
        manifest=(root/"alva.toml").read_text(encoding="utf-8")
        for module,rel in manifest_modules(manifest):
            text=(root/rel).read_text(encoding="utf-8"); self.modules[module]=rel
            em=re.search(r"\(export\s+([^)]*)\)",text,re.S); exports=set(em.group(1).split()) if em else set()
            for m in re.finditer(r"\(fn\s+([A-Za-z0-9_\-]+)",text):
                form=balanced_form(text,m.start()); name=m.group(1)
                pm=re.search(r"\(params\s*((?:\(param.*?\))+?)\s*\(returns",form,re.S)
                params=tuple(re.findall(r"\(param\s+[^\s)]+\s+([^\n]+?\))\)",pm.group(1) if pm else ""))
                sig=json.dumps(params,separators=(",",":")); calls=tuple(sorted(set(re.findall(r"\(call\s+([A-Za-z0-9_.\-]+)",form))))
                q=f"{module}::{name}"; self.symbols[q]=Symbol(rel,module,name,q,sig,form,calls,name in exports)
        for q,s in self.symbols.items():
            for c in s.calls:
                target=c.replace(".","::",1) if "." in c else f"{s.module}::{c}"
                self.callers.setdefault(target,[]).append(q)
    def get(self,q): return self.symbols.get(q)
    def candidates_by_name(self,name): return [x for x in self.symbols.values() if x.name==name]
    def map_symbol(self,old:Symbol,new:'SourceIndex'):
        same=new.get(old.qualified_name)
        if same:return same,"RESOLVED","QUALIFIED_NAME_CONTINUITY"
        # Conventional refactor signal: retained wrapper delegates to one newly named symbol.
        wrapper=new.get(old.qualified_name)
        if wrapper:
            local=[c for c in wrapper.calls if "." not in c and new.get(f"{old.module}::{c}")]
            if len(local)==1:return new.get(f"{old.module}::{local[0]}"),"RESOLVED","DELEGATING_WRAPPER"
        # Removed symbol: deterministic same-module body/signature similarity, unique only.
        scored=[]
        old_tokens=set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*",normalize(old.body)))-{old.name}
        for s in new.symbols.values():
            if s.module!=old.module: continue
            old_literals=set(re.findall(r'\(string\s+"([^"]*)"\)',old.body)); new_literals=set(re.findall(r'\(string\s+"([^"]*)"\)',s.body))
            if old_literals and new_literals and not (old_literals & new_literals): continue
            nt=set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*",normalize(s.body)))-{s.name}; union=old_tokens|nt
            score=len(old_tokens&nt)/len(union) if union else 0
            if score>=0.55: scored.append((score,s))
        scored.sort(key=lambda x:(-x[0],x[1].qualified_name))
        if len(scored)==1 or (len(scored)>1 and scored[0][0]>scored[1][0]): return scored[0][1],"RESOLVED","UNIQUE_SOURCE_SIMILARITY"
        if scored:return None,"AMBIGUOUS","NON_UNIQUE_SOURCE_SIMILARITY"
        return None,"MISSING","NO_SOURCE_CANDIDATE"
