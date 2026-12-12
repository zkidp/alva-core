from __future__ import annotations
import hashlib, json
from .model import Evidence
def make_evidence(obligation_id,verifier_id,verifier_hash,source_revision,dependency_fingerprint,result,order,payload):
    exact=hashlib.sha256(payload).hexdigest(); eid=hashlib.sha256((json.dumps([obligation_id,verifier_id,verifier_hash,source_revision,dependency_fingerprint,result,exact,order],separators=(",",":"))+"\n").encode()).hexdigest()
    return Evidence(eid,obligation_id,verifier_id,verifier_hash,source_revision,dependency_fingerprint,result,exact,order)
