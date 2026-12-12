#!/usr/bin/env python3
"""Validate chain continuity, lifecycle evidence, and visible-package separation."""
import json, sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(p): return json.loads((R/p).read_text(encoding="utf-8"))
def main():
    errors=[]; c=load("P2-01-EVOLUTION-CHAINS.json"); o=load("P2-01-OBLIGATION-LIFECYCLE.json"); v=load("freeze/FUTURE-MODEL-VISIBLE-PROJECTIONS.json")
    by={x["step_id"]:x for x in c["steps"]}
    for prefix in ("STORE","BUILD"):
        prior=None
        for n in range(1,9):
            row=by[f"{prefix}-E{n:02d}"]
            if prior and (row["parent_step_id"]!=prior["step_id"] or row["starting_revision"]!=prior["result_revision"]): errors.append(f"{row['step_id']}: discontinuity")
            prior=row
    result_revs={x["result_revision"] for x in c["steps"]}
    for ob in o["obligations"]:
        if ob["evidence_revision"] not in result_revs: errors.append(f"{ob['obligation_id']}: non-chain evidence")
        if not ob["status_history"]: errors.append(f"{ob['obligation_id']}: empty history")
        if ob["current_status"]=="RETIRED" and ob["status_history"][-1]["status"]!="RETIRED": errors.append(f"{ob['obligation_id']}: retirement mismatch")
    forbidden=("evaluator","reference","targeted_invalid","result_bytes","hidden")
    for row in v["projections"]:
        raw=json.dumps(row["content"],sort_keys=True).lower()
        if any(x in raw for x in forbidden): errors.append(f"{row['step_id']}: hidden/reference leakage")
    out={"status":"PASS" if not errors else "FAIL","errors":errors,"chains":2,"steps":len(c["steps"]),"obligations":len(o["obligations"]),"model_calls_executed":0}
    print(json.dumps(out,sort_keys=True)); return 0 if not errors else 1
if __name__=="__main__": sys.exit(main())
