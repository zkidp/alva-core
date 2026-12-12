#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; f=json.loads((ROOT/"freeze/P2-02-FREEZE.json").read_text(encoding="utf-8")); errors=[]
for row in f["files"]:
    p=ROOT/row["path"]
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=row["sha256"]: errors.append(row["path"])
out={"status":"PASS" if not errors else "FAIL","errors":errors,"validated_files":len(f["files"]),"decision":f["status"],"model_calls_executed":0}
print(json.dumps(out,sort_keys=True));sys.exit(0 if not errors else 1)
