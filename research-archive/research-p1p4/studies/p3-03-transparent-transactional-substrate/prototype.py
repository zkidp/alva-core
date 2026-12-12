"""Zero-model Research-side prototype for a transparent checked source substrate."""
from __future__ import annotations
import difflib
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import uuid


def canonical(value): return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def schema(name, description, properties=None, required=None):
    return {"type": "function", "name": name, "description": description, "parameters": {"type": "object",
        "properties": properties or {}, "required": required or [], "additionalProperties": False}, "strict": False}


REV={"type":"string"}; PATH={"type":"string"}; TEXT={"type":"string"}
TOOLS=[schema("revision","Return the current visible Python source revision."),
    schema("read","Read bounded Python source lines.",{"revision":REV,"path":PATH,"start_line":{"type":"integer"},"line_count":{"type":"integer"}},["revision","path"]),
    schema("search","Search visible Python source text.",{"revision":REV,"text":TEXT},["revision","text"]),
    schema("edit_exact","Apply one revision-bound exact Python source replacement and return an ordinary post-edit check.",{"revision":REV,"path":PATH,"old":TEXT,"new":TEXT},["revision","path","old","new"]),
    schema("diff_bounded","Return a bounded diff from the initially visible source.",{"revision":REV,"max_utf8_bytes":{"type":"integer"}},["revision","max_utf8_bytes"]),
    schema("check","Run the ordinary Python source check.",{"revision":REV},["revision"]),
    schema("test","Run host-owned acceptance and regressions.",{"revision":REV},["revision"]),
    schema("finish","Finish after validating pending source changes.",{"revision":REV,"text":TEXT},["revision","text"])]


def source_revision(root):
    h=hashlib.sha256()
    for path in sorted(Path(root).rglob("*.py")):
        h.update(path.relative_to(root).as_posix().encode()); h.update(b"\0"); h.update(path.read_bytes()); h.update(b"\0")
    return h.hexdigest()


def python_check(root):
    diagnostics=[]
    for path in sorted(Path(root).rglob("*.py")):
        try: compile(path.read_text(encoding="utf-8"),path.as_posix(),"exec")
        except (SyntaxError,UnicodeError) as exc: diagnostics.append({"path":path.relative_to(root).as_posix(),"category":type(exc).__name__,"line":getattr(exc,"lineno",None)})
    return {"status":"PASS" if not diagnostics else "FAIL","diagnostics":diagnostics}


def copy_source(source,destination):
    shutil.copytree(source,destination,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))


class VersionStore:
    def __init__(self,root,baseline):
        self.root=Path(root); self.versions=self.root/"versions"; self.versions.mkdir(parents=True)
        rev=source_revision(baseline); copy_source(baseline,self.versions/rev); self._pointer(rev)
    @property
    def revision(self): return (self.root/"CURRENT").read_text().strip()
    @property
    def source(self): return self.versions/self.revision
    def _pointer(self,revision):
        temp=self.root/("CURRENT."+uuid.uuid4().hex); temp.write_text(revision,encoding="ascii",newline="\n"); os.replace(temp,self.root/"CURRENT")
    def publish(self,source,expected):
        if self.revision!=expected:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
        revision=source_revision(source); destination=self.versions/revision
        if not destination.exists():
            pending=self.versions/(revision+".pending."+uuid.uuid4().hex); copy_source(source,pending); os.replace(pending,destination)
        if self.revision!=expected:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
        self._pointer(revision); return {"ok":True,"revision":revision}


class Host:
    """Both arms expose TOOLS; S1 lifecycle state is host-private."""
    def __init__(self,arm,baseline,workspace,tester=None):
        if arm not in {"S0","S1"}:raise ValueError("arm")
        self.arm=arm; self.workspace=Path(workspace); self.tester=tester or (lambda root:{"task":{"status":"PASS"},"regression":{"status":"PASS"}})
        if arm=="S0":
            self.source=self.workspace/"source";self.initial_snapshot=self.workspace/"initial";copy_source(Path(baseline),self.source);copy_source(Path(baseline),self.initial_snapshot)
        else:self.store=VersionStore(self.workspace/"store",Path(baseline));self.initial_snapshot=self.store.source
        self.initial=source_revision(baseline); self.staging=None; self.base_revision=None; self.patches=[]; self.stage_integrity=None
    def tools(self): return TOOLS
    @property
    def authoritative_revision(self): return source_revision(self.source) if self.arm=="S0" else self.store.revision
    @property
    def visible_root(self): return self.source if self.arm=="S0" else (self.staging if self.staging else self.store.source)
    @property
    def revision(self): return source_revision(self.visible_root)
    def _path(self,root,name):
        rel=Path(name)
        if rel.is_absolute() or ".." in rel.parts or rel.suffix!=".py":return None
        path=Path(root)/rel; return path if path.is_file() else None
    def _guard(self,args):
        if args["revision"]!=self.revision:return {"ok":False,"error":"STALE_SOURCE_REVISION","actual_revision":self.revision}
    def _start(self):
        if self.staging is None:
            self.base_revision=self.store.revision; self.staging=self.workspace/("staging-"+uuid.uuid4().hex); copy_source(self.store.source,self.staging); self.patches=[]; self.stage_integrity=source_revision(self.staging)
    def _apply(self,root,path,old,new):
        target=self._path(root,path)
        if target is None:return {"ok":False,"error":"PATH_NOT_FOUND_OR_ALLOWED"}
        text=target.read_text(encoding="utf-8"); count=text.count(old)
        if count!=1:return {"ok":False,"error":"EXACT_MATCH_COUNT","expected":1,"actual":count}
        target.write_text(text.replace(old,new,1),encoding="utf-8",newline="\n"); return {"ok":True}
    def _clear(self):
        if self.staging and self.staging.exists():shutil.rmtree(self.staging)
        self.staging=None;self.base_revision=None;self.patches=[];self.stage_integrity=None
    def _publish(self):
        if self.staging is None:return {"ok":True,"revision":self.store.revision,"check":python_check(self.store.source)}
        if source_revision(self.staging)!=self.stage_integrity:return {"ok":False,"error":"STAGED_INTEGRITY_ERROR"}
        check=python_check(self.staging)
        if check["status"]!="PASS":return {"ok":False,"error":"CHECK_FAILED","check":check,"revision":self.revision}
        candidate=self.staging; replayed=False
        with tempfile.TemporaryDirectory(dir=self.workspace) as td:
            if self.store.revision!=self.base_revision:
                candidate=Path(td)/"replay";copy_source(self.store.source,candidate)
                for patch in self.patches:
                    result=self._apply(candidate,patch["path"],patch["old"],patch["new"])
                    if not result.get("ok"):return {"ok":False,"error":"STALE_CONFLICT","detail":result["error"],"actual_revision":self.store.revision}
                check=python_check(candidate)
                if check["status"]!="PASS":return {"ok":False,"error":"STALE_CONFLICT","detail":"REPLAY_CHECK_FAILED","check":check,"actual_revision":self.store.revision}
                replayed=True
            expected=self.store.revision
            result=self.store.publish(candidate,expected)
            if not result.get("ok"):return {"ok":False,"error":"STALE_CONFLICT","detail":result["error"],"actual_revision":self.store.revision}
        revision=result["revision"];self._clear();return {"ok":True,"revision":revision,"check":check,"transparent_exact_replay":replayed}
    def external_exact_edit(self,path,old,new):
        with tempfile.TemporaryDirectory(dir=self.workspace) as td:
            candidate=Path(td)/"external";copy_source(self.store.source,candidate);result=self._apply(candidate,path,old,new)
            if not result.get("ok"):return result
            if python_check(candidate)["status"]!="PASS":return {"ok":False,"error":"EXTERNAL_CHECK_FAILED"}
            return self.store.publish(candidate,self.store.revision)
    def dispatch(self,name,args):
        if name=="revision":return {"ok":True,"revision":self.revision}
        if name in {"read","search","edit_exact","diff_bounded","check","test","finish"}:
            stale=self._guard(args)
            if stale:return stale
        if name=="read":
            target=self._path(self.visible_root,args["path"])
            if target is None:return {"ok":False,"error":"PATH_NOT_FOUND_OR_ALLOWED"}
            lines=target.read_text(encoding="utf-8").splitlines();start=args.get("start_line",1);count=args.get("line_count",100)
            if type(start)is not int or type(count)is not int or start<1 or count<1 or count>100 or start>max(1,len(lines)):return {"ok":False,"error":"INVALID_READ_RANGE"}
            end=min(len(lines),start+count-1);return {"ok":True,"revision":self.revision,"path":args["path"],"actual_range":{"start_line":start,"end_line":end},"eof":end>=len(lines),"next_start_line":None if end>=len(lines) else end+1,"text":"\n".join(lines[start-1:end])}
        if name=="search":
            rows=[]
            for p in sorted(self.visible_root.rglob("*.py")):
                for i,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
                    if args["text"] in line:rows.append({"path":p.relative_to(self.visible_root).as_posix(),"line":i,"text":line})
            return {"ok":True,"revision":self.revision,"result":rows}
        if name=="edit_exact":
            if self.arm=="S1":
                self._start();result=self._apply(self.staging,args["path"],args["old"],args["new"])
                if not result.get("ok"):return result
                self.patches.append({k:args[k] for k in ["path","old","new"]});self.stage_integrity=source_revision(self.staging);revision=self.revision
            else:
                result=self._apply(self.source,args["path"],args["old"],args["new"])
                if not result.get("ok"):return result
                revision=self.authoritative_revision
            return {"ok":True,"accepted_mutation":True,"revision":revision,"post_edit_check":python_check(self.visible_root)}
        if name=="diff_bounded":
            before=self.initial_snapshot;chunks=[]
            for p in sorted(self.visible_root.rglob("*.py")):
                rel=p.relative_to(self.visible_root);old=(before/rel).read_text(encoding="utf-8").splitlines(True) if (before/rel).exists() else []
                chunks.extend(difflib.unified_diff(old,p.read_text(encoding="utf-8").splitlines(True),f"a/{rel.as_posix()}",f"b/{rel.as_posix()}"))
            value="".join(chunks);size=len(value.encode())
            return {"ok":False,"error":"TOO_BROAD","candidate_utf8_bytes":size,"max_utf8_bytes":args["max_utf8_bytes"]} if size>args["max_utf8_bytes"] else {"ok":True,"revision":self.revision,"diff":value,"utf8_bytes":size}
        if name in {"check","test","finish"}:
            publication=self._publish() if self.arm=="S1" else {"ok":True,"revision":self.authoritative_revision,"check":python_check(self.source)}
            if not publication.get("ok"):return publication
            if name=="check":return {"ok":True,"revision":publication["revision"],"result":publication["check"]}
            if name=="test":return {"ok":True,"revision":publication["revision"],"result":self.tester(self.source if self.arm=="S0" else self.store.source)}
            return {"ok":True,"revision":publication["revision"],"finished":True,"text":args["text"]}
        return {"ok":False,"error":"TOOL_NOT_ALLOWED"}
