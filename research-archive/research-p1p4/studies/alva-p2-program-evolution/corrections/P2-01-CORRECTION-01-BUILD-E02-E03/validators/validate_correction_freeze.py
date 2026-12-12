#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parents[1];F=ROOT/"freeze/P2-01-CORRECTION-01-FREEZE.json";errors=[]
def load(p):return json.loads(p.read_text(encoding="utf-8"))
f=load(F)
for row in f["files"]:
    p=ROOT/row["path"]
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=row["sha256"]:errors.append({"kind":"file_hash","path":row["path"]})
q=load(HERE/"P2-01-CORRECTION-01-QUALIFICATION.json")
if q["summary"]!={"fail":0,"pass":16} or q["old_broken_regression"]["actual"]!="FAIL":errors.append({"kind":"qualification"})
r=load(HERE/"P2-01-CORRECTION-01-RESOLVER.json")
for row in r["unchanged_evaluators"]:
    p=ROOT/row["path"]
    if hashlib.sha256(p.read_bytes()).hexdigest()!=row["sha256"]:errors.append({"kind":"evaluator_changed","path":row["path"]})
out={"status":"PASS" if not errors else "FAIL","errors":errors,"validated_files":len(f["files"]),"qualification_pass":q["summary"]["pass"],"old_broken_regression":q["old_broken_regression"]["actual"],"model_calls_executed":0}
print(json.dumps(out,sort_keys=True));sys.exit(0 if not errors else 1)
