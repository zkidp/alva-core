from __future__ import annotations
import hashlib, json
from .model import Disposition, Obligation
from .source_revision import semantic_manifest_fingerprint
def dependency_fingerprint(ob:Obligation,index):
    rows=[]
    for dep in sorted(ob.source_dependencies):
        if dep=="@manifest": rows.append((dep,semantic_manifest_fingerprint(index.root))); continue
        s=index.get(dep); rows.append((dep,s.fingerprint() if s else "MISSING"))
    return hashlib.sha256((json.dumps(rows,separators=(",",":"),sort_keys=True)+"\n").encode()).hexdigest()
def classify(ob:Obligation,index,verifier_hash):
    if ob.lifecycle_state=="RETIRED": return Disposition.UNKNOWN.value
    if not ob.evidence_records:return Disposition.UNKNOWN.value
    last=ob.evidence_records[-1]
    if last.verifier_version_hash!=verifier_hash:return Disposition.STALE_REVERIFY.value
    return Disposition.REUSABLE.value if last.dependency_fingerprint==dependency_fingerprint(ob,index) else Disposition.STALE_REVERIFY.value
