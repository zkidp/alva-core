"""Revision-bound ordinary source workbench for ALVA-REC-01."""
from __future__ import annotations
import hashlib, json, py_compile, shutil, subprocess, sys
from pathlib import Path


def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()


def tree_revision(root):
    h=hashlib.sha256()
    for path in sorted(root.glob("*.py")):
        h.update(path.name.encode());h.update(b"\0");h.update(path.read_bytes());h.update(b"\0")
    return h.hexdigest()


def run_probe(script,root):
    p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
    try:result=json.loads(p.stdout)
    except Exception:result={"status":"ERROR","stdout":p.stdout[-2000:],"stderr":p.stderr[-2000:],"returncode":p.returncode}
    return result


class RepairHost:
    def __init__(self,baseline,workspace,public_verifier,hidden_verifier,regression):
        self.root=Path(workspace);shutil.copytree(baseline,self.root)
        self.public_verifier=Path(public_verifier);self.hidden_verifier=Path(hidden_verifier);self.regression=Path(regression)
    @property
    def revision(self):return tree_revision(self.root)
    def tools(self):
        obj={"type":"object","additionalProperties":False}
        def tool(name,description,properties,required):return {"type":"function","name":name,"description":description,"parameters":{**obj,"properties":properties,"required":required},"strict":True}
        rev={"type":"string"};path={"type":"string"}
        return [
            tool("revision","Return the current authoritative source revision.",{},[]),
            tool("read","Read an inclusive line range from a source file.",{"revision":rev,"path":path,"start_line":{"type":"integer"},"end_line":{"type":"integer"}},["revision","path","start_line","end_line"]),
            tool("search","Search source text and return exact matching lines.",{"revision":rev,"text":{"type":"string"}},["revision","text"]),
            tool("edit_exact","Apply one exact source replacement at the current revision.",{"revision":rev,"path":path,"old":{"type":"string"},"new":{"type":"string"}},["revision","path","old","new"]),
            tool("check","Run public Python syntax/import checks.",{"revision":rev},["revision"]),
            tool("test","Run the public verifier only.",{"revision":rev},["revision"]),
            tool("finish","Stop and request final host-owned evaluation.",{"revision":rev},["revision"]),
        ]
    def _rev(self,args):
        if args.get("revision")!=self.revision:return {"ok":False,"error":{"code":"STALE_REVISION","current_revision":self.revision}}
    def dispatch(self,name,args):
        if name=="revision":return {"ok":True,"revision":self.revision}
        stale=self._rev(args)
        if stale:return stale
        if name=="read":
            path=self.root/args["path"]
            if path.parent!=self.root or path.suffix!=".py" or not path.is_file():return {"ok":False,"error":{"code":"INVALID_PATH"}}
            lines=path.read_text(encoding="utf-8").splitlines();start=args["start_line"];end=args["end_line"]
            if start<1 or end<start or start>len(lines):return {"ok":False,"error":{"code":"INVALID_READ_RANGE","valid":{"start":1,"end":len(lines)}}}
            actual_end=min(end,len(lines));return {"ok":True,"path":path.name,"actual_range":{"start":start,"end":actual_end},"eof":actual_end==len(lines),"next_line":None if actual_end==len(lines) else actual_end+1,"content":"\n".join(lines[start-1:actual_end])}
        if name=="search":
            matches=[]
            for path in sorted(self.root.glob("*.py")):
                for line_no,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
                    if args["text"] in line:matches.append({"path":path.name,"line":line_no,"text":line})
            return {"ok":True,"matches":matches}
        if name=="edit_exact":
            path=self.root/args["path"]
            if path.parent!=self.root or path.suffix!=".py" or not path.is_file():return {"ok":False,"accepted_mutation":False,"error":{"code":"INVALID_PATH"}}
            text=path.read_text(encoding="utf-8");old=args["old"]
            if not old or text.count(old)!=1:return {"ok":False,"accepted_mutation":False,"error":{"code":"EXACT_MATCH_COUNT","count":text.count(old)}}
            path.write_text(text.replace(old,args["new"],1),encoding="utf-8",newline="\n")
            return {"ok":True,"accepted_mutation":True,"revision":self.revision}
        if name=="check":
            errors=[]
            for path in sorted(self.root.glob("*.py")):
                try:py_compile.compile(str(path),doraise=True)
                except Exception as exc:errors.append({"path":path.name,"kind":type(exc).__name__,"message":str(exc)[:1000]})
            return {"ok":True,"result":{"status":"PASS" if not errors else "FAIL","errors":errors},"revision":self.revision}
        if name=="test":return {"ok":True,"result":{"public":run_probe(self.public_verifier,self.root)},"revision":self.revision}
        if name=="finish":return {"ok":True,"revision":self.revision}
        return {"ok":False,"error":{"code":"UNKNOWN_TOOL"}}
    def final_evaluate(self):
        check=self.dispatch("check",{"revision":self.revision})["result"]
        public=run_probe(self.public_verifier,self.root);hidden=run_probe(self.hidden_verifier,self.root);regression=run_probe(self.regression,self.root)
        return {"check":check,"public":public,"hidden":hidden,"regression":regression,"final_correct":all(x.get("status")=="PASS" for x in [check,public,hidden,regression])}
