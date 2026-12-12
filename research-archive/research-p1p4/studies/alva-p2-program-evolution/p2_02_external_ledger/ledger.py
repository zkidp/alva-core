from __future__ import annotations
import copy, hashlib, json
from dataclasses import asdict
from .evidence import make_evidence
from .invalidation import classify,dependency_fingerprint
from .lifecycle import introduce,retire
from .model import Lifecycle,Obligation,SourceBinding
_AUTH=object(); _VERIFY=object()
class Ledger:
    def __init__(self): self._obs={}; self._events=[]; self._head="0"*64; self._order=0
    def _append(self,kind,payload):
        self._order+=1; row={"order":self._order,"kind":kind,"payload":payload,"previous":self._head}; row["event_sha256"]=hashlib.sha256((json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest(); self._head=row["event_sha256"]; self._events.append(row)
    def authority_port(self): return AuthorityPort(self,_AUTH)
    def verifier_port(self): return VerifierPort(self,_VERIFY)
    def query(self):
        from .query import ReadOnlyQuery
        return ReadOnlyQuery(self)
    def snapshot(self): return {"schema":"p2-s1-ledger-v1","authority":"SOURCE","event_head":self._head,"events":copy.deepcopy(self._events),"obligations":[self._obs[k].json() for k in sorted(self._obs)]}
    def validate_chain(self):
        prev="0"*64
        for row in self._events:
            x=dict(row); got=x.pop("event_sha256")
            if x["previous"]!=prev or hashlib.sha256((json.dumps(x,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()!=got:return False
            prev=got
        return prev==self._head
class AuthorityPort:
    def __init__(self,l,cap):
        if cap is not _AUTH: raise PermissionError()
        self._l=l
    def introduce(self,ob):
        if ob.obligation_id in self._l._obs: raise ValueError("history is immutable")
        introduce(ob,ob.introduced_at_step,ob.active_from_revision); self._l._obs[ob.obligation_id]=ob; self._l._append("INTRODUCE",{"obligation_id":ob.obligation_id,"step":ob.introduced_at_step})
    def retire(self,oid,step,reason):
        ob=self._l._obs[oid]; retire(ob,step,reason,True); self._l._append("RETIRE",{"obligation_id":oid,"step":step,"reason":reason})
    def bind(self,oid,binding,deps,step):
        ob=self._l._obs[oid]; ob.current_binding=binding; ob.source_dependencies=sorted(set(deps)); ob.history.append({"event":"BOUND","step":step,"binding":asdict(binding)}); self._l._append("BIND",{"obligation_id":oid,"step":step,"binding":asdict(binding)})
class VerifierPort:
    def __init__(self,l,cap):
        if cap is not _VERIFY: raise PermissionError()
        self._l=l
    def classify_all(self,index,verifier_hash):
        out={}
        for oid,ob in self._l._obs.items(): ob.current_evidence_disposition=classify(ob,index,verifier_hash); out[oid]=ob.current_evidence_disposition
        return out
    def record(self,oid,verifier_id,verifier_hash,source_revision,index,result,payload):
        ob=self._l._obs[oid]
        if ob.lifecycle_state==Lifecycle.RETIRED.value: raise ValueError("retired obligation cannot receive current PASS")
        ev=make_evidence(oid,verifier_id,verifier_hash,source_revision,dependency_fingerprint(ob,index),result,self._l._order+1,payload); ob.evidence_records.append(ev)
        ob.lifecycle_state=Lifecycle.SATISFIED.value if result=="PASS" else Lifecycle.VIOLATED.value if result=="FAIL" else Lifecycle.UNKNOWN.value
        ob.current_evidence_disposition="REUSABLE" if result=="PASS" else "UNKNOWN"; ob.history.append({"event":"VERIFIED","source_revision":source_revision,"result":result,"evidence_id":ev.evidence_id}); self._l._append("VERIFY",{"obligation_id":oid,"result":result,"evidence_id":ev.evidence_id}); return ev
