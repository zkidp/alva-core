from __future__ import annotations
import hashlib, json, re
from pathlib import Path

def canonical_json(x): return (json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def manifest_modules(text: str):
    rows=[]
    for line in text.splitlines():
        m=re.fullmatch(r'\s*"([^"]+)"\s*=\s*"([^"]+)"\s*',line)
        if m: rows.append((m.group(1),m.group(2)))
    return sorted(rows)
def source_authority(root: Path):
    manifest=(root/"alva.toml").read_bytes(); mods=manifest_modules(manifest.decode("utf-8"))
    rows=[{"kind":"manifest","path":"alva.toml","sha256":sha(manifest),"bytes":len(manifest)}]
    for name,rel in mods:
        b=(root/rel).read_bytes(); rows.append({"kind":"module","module":name,"path":Path(rel).as_posix(),"sha256":sha(b),"bytes":len(b)})
    # The revision binds exact manifest bytes, exact paths and all declared source bytes.
    return sha(canonical_json(rows)), rows
def semantic_manifest_fingerprint(root: Path): return sha(canonical_json(manifest_modules((root/"alva.toml").read_text(encoding="utf-8"))))

class SourceAuthority:
    """Linear source-authoritative history; ledger metadata cannot advance it."""
    def __init__(self, root: Path):
        rev,_=source_authority(root); self.current_revision=rev; self.history=[rev]
    def advance(self, root: Path, expected_predecessor: str):
        if expected_predecessor!=self.current_revision: raise ValueError("SOURCE_PREDECESSOR_MISMATCH")
        rev,_=source_authority(root)
        if rev in self.history: raise ValueError("SOURCE_ROLLBACK_OR_REPLAY")
        self.current_revision=rev; self.history.append(rev); return rev
