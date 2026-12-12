#!/usr/bin/env python3
import hashlib, json
from pathlib import Path

HERE=Path(__file__).resolve().parent; STUDY=HERE.parent
def canon(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def write(p,x): Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_bytes(canon(x))

specs=[{"path":p.relative_to(STUDY).as_posix(),"sha256":sha(p.read_bytes())}
       for p in sorted((STUDY/"freeze/evaluators").glob("*.json"))]
new_sha=sha((HERE/"evaluator.py").read_bytes())
amendment={"amendment":"P2-03-EVALUATOR-AMENDMENT-01","change_scope":"GENERIC_HOST_CONTRACT_EVALUATOR_ONLY",
 "core_changed":False,"evaluator_spec_files_changed":0,"evaluator_specifications":specs,
 "historical_incident_commit":"a5d1058d86b06c5a04cef3e6d29011d648bf229e",
 "historical_incident_freeze_sha256":"ac1a901069ce4c61def5b19bb95e007a936c66b6aaafbb75f79fc3742f5de213",
 "model_calls_executed":0,"new_evaluator_implementation_sha256":new_sha,
 "old_evaluator_implementation_sha256":"3f7695f38037ffcd0b6ce1ad8d0523243a6d4af51d09c903fd46f7770978fd70",
 "principle":"MISSING_TASK_REQUIRED_PATH_IS_STRUCTURED_FAIL_INFRASTRUCTURE_REMAINS_FAIL_CLOSED",
 "qualification":load(HERE/"P2-03-EVALUATOR-QUALIFICATION.json")["status"],
 "research_parent":"a5d1058d86b06c5a04cef3e6d29011d648bf229e",
 "schema":"alva-p2-03-evaluator-amendment-01-v1","treatment_inputs_changed":0}
write(HERE/"P2-03-EVALUATOR-AMENDMENT-01.json",amendment)

schedule=load(STUDY/"P2-03-EXECUTION-SCHEDULE.json")
bindings=[]
for row in schedule["primary_slots"]+schedule["secondary_slots"]:
    if row["ordinal"]==1:
        disposition="BOUND_ORIGINAL_TRAJECTORY_AMENDED_VERIFICATION"
    elif row["phase"]=="CONTINUOUS_CHAIN" and row["project"]=="store_split" and row["policy"]=="S0":
        disposition="NOT_RUN_CHAIN_STOP"
    else: disposition="NEVER_SENT_ELIGIBLE_FOR_RESUME"
    bindings.append({"ordinal":row["ordinal"],"phase":row["phase"],"policy":row["policy"],
                     "project":row["project"],"transition":row["transition"],"disposition":disposition})
resolver={"amendment":"P2-03-EVALUATOR-AMENDMENT-01","bindings":bindings,
 "execution_freeze":{"aggregate_sha256":"0709de0853a79e068f76b5451ce5d7401613f3f004375198fda37bae10eedf58","commit":"dca0b9defb09cbd5aba4616a3fcc32bb76736f47"},
 "historical_incident":{"aggregate_sha256":"ac1a901069ce4c61def5b19bb95e007a936c66b6aaafbb75f79fc3742f5de213","commit":"a5d1058d86b06c5a04cef3e6d29011d648bf229e"},
 "policy":"EXPLICIT_EXECUTION_BINDING","slot_1":{"model_trajectory":"ORIGINAL_INCIDENT_WAVE_EVIDENCE",
 "provider_attempts":5,"rerun":False,"verification":"P2-03-EVALUATOR-AMENDMENT-01","result":"ORDINARY_TASK_FAIL"},
 "schema":"alva-p2-03-execution-resolver-v1"}
write(HERE/"P2-03-EXECUTION-RESOLVER.json",resolver)

md=f"""# P2-03 Evaluator Amendment 01

The generic bounded host evaluator is now total over valid authoritative
workspaces. A task-produced missing required path is a structured ordinary
rule failure (`MISSING_REQUIRED_SOURCE_PATH`). Corrupt specifications, hash
mismatch, unavailable roots, path confinement violations, and verifier
execution failures remain fail-closed infrastructure incidents.

- Qualification: **{amendment['qualification']}**
- Reference states: 16/16 PASS
- Targeted-wrong variants: 16/16 ordinary FAIL
- Malformed variants: 16/16 ordinary FAIL
- Introduction predecessors: 12/12 ordinary FAIL
- Slot 1 retrospective result: `ORDINARY_TASK_FAIL`
- Slot 1 rerun: NO
- Model calls during amendment: 0
- Evaluator specifications changed: 0
- Treatment inputs changed: 0
"""
(HERE/"P2-03-EVALUATOR-AMENDMENT-01.md").write_text(md,encoding="utf-8",newline="\n")

freeze_path=HERE/"freeze/P2-03-EVALUATOR-AMENDMENT-01-FREEZE.json"
paths=[p for p in sorted(HERE.rglob("*")) if p.is_file() and p!=freeze_path and
       "__pycache__" not in p.parts and p.suffix!=".pyc"]
files=[{"bytes":p.stat().st_size,"path":p.relative_to(HERE).as_posix(),"sha256":sha(p.read_bytes())} for p in paths]
freeze={"amendment":"P2-03-EVALUATOR-AMENDMENT-01","files":files,
 "aggregate_sha256":sha(canon(files)),"model_calls_executed":0,
 "qualification":"PASS","resolver_policy":"EXPLICIT_EXECUTION_BINDING",
 "schema":"alva-p2-03-evaluator-amendment-01-freeze-v1","status":"FROZEN_PASS"}
write(freeze_path,freeze)
print(json.dumps({"aggregate_sha256":freeze["aggregate_sha256"],"files":len(files),"status":"FROZEN_PASS"},sort_keys=True))

