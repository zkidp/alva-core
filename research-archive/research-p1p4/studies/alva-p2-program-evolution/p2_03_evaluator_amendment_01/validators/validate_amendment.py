#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
canon=lambda x:(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
sha=lambda b:hashlib.sha256(b).hexdigest()
load=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
freeze=load(HERE/"freeze/P2-03-EVALUATOR-AMENDMENT-01-FREEZE.json");errors=[]
for row in freeze["files"]:
 p=HERE/row["path"]
 if not p.is_file() or p.stat().st_size!=row["bytes"] or sha(p.read_bytes())!=row["sha256"]:errors.append(row["path"])
if sha(canon(freeze["files"]))!=freeze["aggregate_sha256"]:errors.append("aggregate")
q=load(HERE/"P2-03-EVALUATOR-QUALIFICATION.json")
if q["status"]!="PASS" or q["model_calls_executed"]!=0:errors.append("qualification")
r=load(HERE/"P2-03-EXECUTION-RESOLVER.json")
if r["policy"]!="EXPLICIT_EXECUTION_BINDING" or r["slot_1"]["rerun"]:errors.append("resolver")
a=load(HERE/"P2-03-EVALUATOR-AMENDMENT-01.json")
if a["evaluator_spec_files_changed"]!=0 or a["treatment_inputs_changed"]!=0:errors.append("scope")
print(json.dumps({"errors":errors,"status":"PASS" if not errors else "FAIL","validated_files":len(freeze["files"])},sort_keys=True));sys.exit(bool(errors))
