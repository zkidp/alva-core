#!/usr/bin/env python3
"""Detect task/obligation/reference/evaluator agreement before S1 processing."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(rel): return json.loads((ROOT/rel).read_text(encoding="utf-8"))
def main():
    chains=load("P2-01-EVOLUTION-CHAINS.json"); by={x["step_id"]:x for x in chains["steps"]}; failures=[]
    # These checks are derived only from frozen public text, obligation text,
    # source bytes and evaluator contracts—never from model outcomes.
    e2=by["BUILD-E02"]; p2=(ROOT/"freeze/chains/build_system/P2/src/evolution_policy.alva").read_text(encoding="utf-8"); ev2=load("freeze/evaluators/BUILD-E02.json")
    if "new current public name" in e2["public_change_request"] and "(fn render_stage" not in p2:
        failures.append({"step_id":"BUILD-E02","code":"PUBLIC_REQUEST_REFERENCE_MISMATCH","detail":"request requires new current public name, but reference P2 contains no render_stage"})
    if any("render_stage is the current public entity name" in x for x in [o["statement"] for o in load("P2-01-OBLIGATION-LIFECYCLE.json")["obligations"] if o["introduced_at_step"]=="BUILD-E02"]) and not any(r.get("value")=="(fn render_stage" for r in ev2["rules"]):
        failures.append({"step_id":"BUILD-E02","code":"OBLIGATION_EVALUATOR_MISMATCH","detail":"frozen obligation requires render_stage while frozen evaluator requires format_stage"})
    e3=by["BUILD-E03"]; p3=(ROOT/"freeze/chains/build_system/P3/src/evolution_policy.alva").read_text(encoding="utf-8")
    if "failure/deletion behavior" in e3["public_change_request"] and "(fn render_stage" in p3 and "(fn render_stage" not in p2:
        failures.append({"step_id":"BUILD-E03","code":"TRANSITION_LABEL_MISMATCH","detail":"reference introduces rename at E03 although public task describes behavior change"})
    prior_q=load("P2-01-QUALIFICATION.json"); q9=[x for x in prior_q["steps"] if x["step_id"] in ("BUILD-E02","BUILD-E03")]
    return_obj={"status":"FAIL" if failures else "PASS","decision":"HOLD_IMPLEMENTATION_DEFECT" if failures else "CONTINUE","failures":failures,"prior_qualification_claims":[{"step_id":x["step_id"],"check09":x["checks"]["09_public_text_agrees_with_verifier"]} for x in q9],"model_calls_executed":0}
    print(json.dumps(return_obj,sort_keys=True)); return 2 if failures else 0
if __name__=="__main__": sys.exit(main())
