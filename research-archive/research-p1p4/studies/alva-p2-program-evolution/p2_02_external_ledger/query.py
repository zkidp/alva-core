from __future__ import annotations
import copy
class ReadOnlyQuery:
    def __init__(self,ledger): self.__ledger=ledger
    def list_active_obligations(self): return [x.obligation_id for x in self.__ledger._obs.values() if x.lifecycle_state!="RETIRED"]
    def inspect_obligation(self,oid): return copy.deepcopy(self.__ledger._obs[oid].json())
    def list_stale_or_unknown_evidence(self): return [x.obligation_id for x in self.__ledger._obs.values() if x.lifecycle_state!="RETIRED" and x.current_evidence_disposition in ("STALE_REVERIFY","UNKNOWN")]
    def inspect_obligation_binding(self,oid):
        x=self.__ledger._obs[oid].current_binding; return copy.deepcopy(x.__dict__) if x else None
