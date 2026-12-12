"""Shared P3 Python workbench with conventional and transactional mutation arms."""
from __future__ import annotations
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p3_substrate", HERE / "transactional_substrate.py")
SUB = importlib.util.module_from_spec(spec); spec.loader.exec_module(SUB)


def schema(name, description, properties=None, required=None):
    return {"type":"function","name":name,"description":description,"parameters":{"type":"object",
        "properties":properties or {},"required":required or [],"additionalProperties":False},"strict":False}


REV={"type":"string"}; PATH={"type":"string"}; TEXT={"type":"string"}; TX={"type":"string"}
COMMON=[schema("revision","Return current authoritative source revision."),
    schema("read","Read bounded Python source lines.",{"revision":REV,"path":PATH,"start_line":{"type":"integer"},"line_count":{"type":"integer"},"transaction_id":TX},["revision","path"]),
    schema("search","Search Python source text.",{"revision":REV,"text":TEXT,"transaction_id":TX},["revision","text"])]
TAIL=[schema("check","Check current authoritative Python source.",{"revision":REV},["revision"]),
    schema("test","Run host-owned task and regression acceptance.",{"revision":REV},["revision"]),
    schema("finish","End this run.",{"text":TEXT},["text"])]
S0_COMMON=[COMMON[0],schema("read","Read bounded authoritative Python source lines.",{"revision":REV,"path":PATH,"start_line":{"type":"integer"},"line_count":{"type":"integer"}},["revision","path"]),
    schema("search","Search authoritative Python source text.",{"revision":REV,"text":TEXT},["revision","text"])]
S0_TOOLS=S0_COMMON+[schema("edit_exact","Apply one exact source replacement.",{"revision":REV,"path":PATH,"old":TEXT,"new":TEXT},["revision","path","old","new"]),
    schema("diff_bounded","Return a bounded diff from the initial source.",{"revision":REV,"max_utf8_bytes":{"type":"integer"}},["revision","max_utf8_bytes"])]+TAIL
S1_TOOLS=COMMON+[schema("begin_change","Begin a private source transaction.",{"base_revision":REV},["base_revision"]),
    schema("stage_exact_patch","Stage one exact patch and immediately check the staged source.",{"transaction_id":TX,"staged_revision":REV,"path":PATH,"old":TEXT,"new":TEXT},["transaction_id","staged_revision","path","old","new"]),
    schema("diff_bounded","Return a bounded staged diff.",{"transaction_id":TX,"staged_revision":REV,"max_utf8_bytes":{"type":"integer"}},["transaction_id","staged_revision","max_utf8_bytes"]),
    schema("transaction_check","Check the exact staged source.",{"transaction_id":TX,"staged_revision":REV},["transaction_id","staged_revision"]),
    schema("commit_change","Commit the exact staged source after rechecking it.",{"transaction_id":TX,"base_revision":REV,"staged_revision":REV},["transaction_id","base_revision","staged_revision"])]+TAIL


def tree_hash(root): return SUB.source_revision(root)


class Workbench:
    def __init__(self, arm, baseline, task_root, workspace, evaluator):
        self.arm, self.task_root, self.workspace, self.evaluator = arm, Path(task_root), Path(workspace), Path(evaluator)
        self.perturbation_spec = json.loads((self.task_root/"PERTURBATION.json").read_text()) if (self.task_root/"PERTURBATION.json").exists() else None
        self.perturbation_applied=False; self.perturbation_event=None; self.transactions={}
        if arm=="S0":
            ignored=shutil.ignore_patterns("__pycache__","*.pyc")
            self.source=self.workspace/"source"; shutil.copytree(baseline,self.source,ignore=ignored); self.initial_snapshot=self.workspace/"initial"; shutil.copytree(baseline,self.initial_snapshot,ignore=ignored)
        else:
            self.store=SUB.SourceStore(self.workspace/"store"); self.store.initialize(baseline)

    @property
    def current_source(self): return self.source if self.arm=="S0" else self.store.current_source
    @property
    def revision(self): return tree_hash(self.current_source)
    def tools(self): return S0_TOOLS if self.arm=="S0" else S1_TOOLS

    def _select(self,args):
        txid=args.get("transaction_id")
        if txid:
            tx=self.transactions.get(txid)
            if tx is None: return None,{"ok":False,"error":"UNKNOWN_TRANSACTION"}
            root=tx.staging
        else: root=self.current_source
        actual=tree_hash(root)
        if args["revision"]!=actual: return None,{"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":actual}
        return root,None

    def _path(self,root,name):
        rel=Path(name)
        if rel.is_absolute() or ".." in rel.parts or rel.suffix!=".py": return None
        path=root/rel
        return path if path.is_file() else None

    def _eval(self,spec_name):
        import subprocess,sys
        run=subprocess.run([sys.executable,str(self.evaluator),"--source",str(self.current_source),"--spec",str(self.task_root/spec_name)],capture_output=True,text=True,timeout=60)
        if run.returncode: return {"status":"INFRASTRUCTURE_HOLD","stderr":run.stderr}
        return json.loads(run.stdout)

    def dispatch(self,name,args):
        if name=="revision": return {"ok":True,"revision":self.revision,"active_transactions":[{"transaction_id":k,"base_revision":v.base_revision,"staged_revision":tree_hash(v.staging)} for k,v in self.transactions.items() if not v.committed]}
        if name in {"read","search"}:
            root,error=self._select(args)
            if error:return error
            if name=="search":
                rows=[]
                for p in sorted(root.rglob("*.py")):
                    for i,line in enumerate(p.read_text().splitlines(),1):
                        if args["text"] in line: rows.append({"path":p.relative_to(root).as_posix(),"line":i,"text":line})
                return {"ok":True,"revision":args["revision"],"result":rows}
            path=self._path(root,args["path"])
            if path is None:return {"ok":False,"error":"PATH_NOT_FOUND_OR_ALLOWED"}
            lines=path.read_text().splitlines(); start=args.get("start_line",1); count=args.get("line_count",100)
            if type(start) is not int or type(count) is not int or start<1 or count<1 or count>100 or start>max(1,len(lines)):
                return {"ok":False,"error":"INVALID_READ_RANGE","legal":{"start_line":[1,max(1,len(lines))],"line_count":[1,100]}}
            end=min(len(lines),start-1+count); return {"ok":True,"revision":args["revision"],"path":args["path"],"actual_range":{"start_line":start,"end_line":end},"eof":end>=len(lines),"next_start_line":None if end>=len(lines) else end+1,"text":"\n".join(lines[start-1:end])}
        if name=="check":
            if args["revision"]!=self.revision:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
            return {"ok":True,"revision":self.revision,"result":SUB.python_check(self.current_source)}
        if name=="test":
            if args["revision"]!=self.revision:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
            value={"task":self._eval("acceptance.json"),"regression":self._eval("regression.json")}
            if (self.task_root/"concurrent-fact.json").exists() and self.perturbation_applied:value["concurrent_fact"]=self._eval("concurrent-fact.json")
            return {"ok":True,"revision":self.revision,"result":value}
        if name=="finish": return {"ok":True,"finished":True,"text":args["text"]}
        if self.arm=="S0": return self._s0(name,args)
        return self._s1(name,args)

    def _s0(self,name,args):
        if name=="edit_exact":
            if args["revision"]!=self.revision:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
            path=self._path(self.source,args["path"])
            if path is None:return {"ok":False,"error":"PATH_NOT_FOUND_OR_ALLOWED"}
            text=path.read_text(); count=text.count(args["old"])
            if count!=1:return {"ok":False,"error":"EXACT_MATCH_COUNT","actual":count,"expected":1}
            path.write_text(text.replace(args["old"],args["new"],1),encoding="utf-8",newline="\n")
            return {"ok":True,"accepted_mutation":True,"revision":self.revision}
        if name=="diff_bounded":
            if args["revision"]!=self.revision:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
            import difflib
            chunks=[]
            for p in sorted(self.source.rglob("*.py")):
                rel=p.relative_to(self.source); before=(self.initial_snapshot/rel).read_text().splitlines(True); after=p.read_text().splitlines(True)
                chunks.extend(difflib.unified_diff(before,after,f"a/{rel.as_posix()}",f"b/{rel.as_posix()}"))
            value="".join(chunks); size=len(value.encode())
            return {"ok":False,"error":"TOO_BROAD","candidate_utf8_bytes":size,"max_utf8_bytes":args["max_utf8_bytes"]} if size>args["max_utf8_bytes"] else {"ok":True,"diff":value,"utf8_bytes":size}
        return {"ok":False,"error":"TOOL_NOT_ALLOWED"}

    def _s1(self,name,args):
        if name=="begin_change":
            try: tx=self.store.begin(args["base_revision"])
            except ValueError:return {"ok":False,"error":"STALE_BASE_REVISION","actual_revision":self.revision}
            self.transactions[tx.transaction_id]=tx; return {"ok":True,"transaction_id":tx.transaction_id,"base_revision":tx.base_revision,"staged_revision":tree_hash(tx.staging)}
        tx=self.transactions.get(args.get("transaction_id"))
        if tx is None:return {"ok":False,"error":"UNKNOWN_TRANSACTION"}
        staged=tree_hash(tx.staging)
        if args.get("staged_revision")!=staged:return {"ok":False,"error":"STALE_STAGED_REVISION","actual_staged_revision":staged}
        if name=="stage_exact_patch":
            try:return tx.stage_exact_patch(args["path"],args["old"],args["new"])
            except ValueError:return {"ok":False,"error":"STALE_BASE_REVISION","actual_revision":self.revision}
        if name=="diff_bounded":
            try:return tx.bounded_diff(args["max_utf8_bytes"])
            except ValueError:return {"ok":False,"error":"STALE_BASE_REVISION","actual_revision":self.revision}
        if name=="transaction_check":
            try:return {"ok":True,"transaction_id":tx.transaction_id,"staged_revision":staged,"result":tx.check()}
            except ValueError:return {"ok":False,"error":"STALE_BASE_REVISION","actual_revision":self.revision}
        if name=="commit_change":
            if args["base_revision"]!=tx.base_revision:return {"ok":False,"error":"BASE_REVISION_MISMATCH"}
            try:return tx.commit()
            except ValueError:return {"ok":False,"error":"STALE_BASE_REVISION","actual_revision":self.revision}
        return {"ok":False,"error":"TOOL_NOT_ALLOWED"}

    def apply_perturbation_once(self):
        if not self.perturbation_spec or self.perturbation_applied:return None
        before=self.revision; concurrent=self.task_root/"concurrent"
        changed=self.perturbation_spec["baseline_files_replaced"]
        if self.arm=="S0":
            for name in changed:
                target=self.source/name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(concurrent/name,target)
            result={"ok":True,"revision":self.revision,"publication":"S0_EXACT_CONCURRENT_SOURCE_EDIT"}
        else:
            temp=self.workspace/"concurrent-source"; shutil.copytree(self.current_source,temp)
            for name in changed: shutil.copy2(concurrent/name,temp/name)
            result=self.store.install_external_tree(temp,before)
        if not result.get("ok"):raise RuntimeError("PERTURBATION_APPLICATION_FAILED")
        self.perturbation_applied=True; self.perturbation_event={"trigger":"AFTER_FIRST_ACCEPTED_MUTATION_BEFORE_ACTION_TAIL_CONTINUES","before_revision":before,"after_revision":self.revision,"changed_paths":changed}
        return self.perturbation_event
