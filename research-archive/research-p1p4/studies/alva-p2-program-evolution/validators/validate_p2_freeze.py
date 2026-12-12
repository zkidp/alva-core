#!/usr/bin/env python3
"""Read-only integrity validator for the committed P2-00/P2-01 freeze."""
import hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; FREEZE=ROOT/"freeze"
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def main():
    f=json.loads((FREEZE/"P2-01-FREEZE.json").read_text(encoding="utf-8")); errors=[]
    for row in f["files"]:
        p=ROOT/row["path"]
        if not p.is_file() or sha(p.read_bytes())!=row["sha256"]: errors.append(row["path"])
    q=json.loads((ROOT/"P2-01-QUALIFICATION.json").read_text(encoding="utf-8"))
    if q["summary"]!={"fail":0,"pass":16}: errors.append("qualification summary")
    c=json.loads((ROOT/"P2-01-EVOLUTION-CHAINS.json").read_text(encoding="utf-8"))
    if len(c["steps"])!=16: errors.append("step count")
    o=json.loads((ROOT/"P2-01-OBLIGATION-LIFECYCLE.json").read_text(encoding="utf-8"))
    if any(x["current_status"] not in o["allowed_statuses"] for x in o["obligations"]): errors.append("obligation status")
    print(json.dumps({"status":"PASS" if not errors else "FAIL","errors":errors,"validated_files":len(f["files"]),"model_calls_executed":0},sort_keys=True))
    return 0 if not errors else 1
if __name__=="__main__": sys.exit(main())
