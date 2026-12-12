"""Freeze ALVA-REC-01 execution after zero-model qualification."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);a=ap.parse_args();validation=json.loads((HERE/"ZERO-MODEL-VALIDATION.json").read_text());manifest=json.loads((HERE/"SNAPSHOT-MANIFEST.json").read_text())
    if validation["status"]!="PASS" or manifest["eligible_snapshots"]!=24:raise SystemExit("ZERO_MODEL_GATE_FAILED")
    arms=["BASELINE","FACTS_TEXT","STRUCTURED_SLICE"];schedule=[]
    for snapshot_index,row in enumerate(manifest["snapshots"]):
        order=arms[snapshot_index%3:]+arms[:snapshot_index%3]
        stage=1 if snapshot_index<4 else 2
        for arm in order:schedule.append({"ordinal":len(schedule)+1,"id":f"REC01-{row['id']}-{arm}","snapshot_id":row["id"],"arm":arm,"stage":stage,"failure_family":row["failure_family"],"task_family":row["task_family"]})
    spec={"schema":"alva.rec-01.execution-spec.v1","classification":"DEVELOPMENTAL_FAILURE_GROUNDED_REPAIR_EVIDENCE_PILOT","model":"gpt-5.6-luna","reasoning":"high","responses_endpoint":"https://api.openai.com/v1/responses","input_token_counter":{"endpoint":"https://api.openai.com/v1/responses/input_tokens","timeout_seconds":30,"estimate_bytes_per_token":1},"limits":{"max_generation_requests":20,"max_model_tool_calls":80,"total_provider_tokens":180000,"max_output_tokens":8192,"max_request_bytes":131072,"wall_seconds":1800,"request_timeout_seconds":180,"concurrency":1},"stage1":{"snapshots":4,"runs":12,"continuation":"MECHANICAL_EXECUTION_VALIDITY_ONLY_NO_CORRECTNESS_INSPECTION"},"stage2":{"snapshots":20,"runs":60},"retry":False,"replacement":False,"extra_run":False,"provider_policy_rejection":"CANDIDATE_LOCAL_PROVIDER_PROMPT_REJECTED"}
    save(HERE/"EXECUTION-SPEC.json",spec)
    paths={name:HERE/name for name in ["run_slot.py","host.py","mechanism.py","task_catalog.py","SYSTEM-PROMPT.txt","EXECUTION-SPEC.json"]};paths["action_drain.py"]=HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py";paths["budget.py"]=HERE.parent/"wf-02-common-workflow-repair"/"budget.py"
    bindings={name:{"path":path.relative_to(RESEARCH).as_posix(),"sha256":sha(path)} for name,path in paths.items()}
    freeze={"schema":"alva.rec-01.execution-freeze.v1","research_start":"c43470346922bda7165b548823c06b99f128902d","branch":"codex/alva-rec-01-failure-grounded-repair-evidence","private_snapshot_freeze_sha256":sha(a.private_root/"PRIVATE-SNAPSHOT-FREEZE.json"),"snapshot_manifest_sha256":sha(HERE/"SNAPSHOT-MANIFEST.json"),"zero_model_validation_sha256":sha(HERE/"ZERO-MODEL-VALIDATION.json"),"runtime_bindings":bindings,"schedule":schedule,"stage1_runs":12,"stage2_runs":60,"total_runs":72,"model_execution":"NOT_STARTED"}
    save(HERE/"EXECUTION-FREEZE.json",freeze);print(json.dumps({"status":"PASS","runs":len(schedule),"stage1":12,"stage2":60,"private_sha256":freeze["private_snapshot_freeze_sha256"]},indent=2))
if __name__=="__main__":main()
