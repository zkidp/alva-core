from __future__ import annotations
from .model import Lifecycle, Obligation
def introduce(ob:Obligation,step,revision):
    if ob.lifecycle_state!=Lifecycle.ACTIVE_UNVERIFIED.value: raise ValueError("new obligation must begin ACTIVE_UNVERIFIED")
    ob.history.append({"event":"INTRODUCED","step":step,"source_revision":revision})
def retire(ob:Obligation,step,reason,authority):
    if not authority: raise PermissionError("retirement requires frozen task authority")
    if ob.lifecycle_state==Lifecycle.RETIRED.value: raise ValueError("already retired")
    ob.lifecycle_state=Lifecycle.RETIRED.value; ob.retirement_step=step; ob.retirement_reason=reason
    ob.current_evidence_disposition="UNKNOWN"; ob.history.append({"event":"RETIRED","step":step,"reason":reason})
