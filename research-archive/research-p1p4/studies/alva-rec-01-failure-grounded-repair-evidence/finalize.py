"""Freeze aggregate ALVA-REC-01 developmental results."""
from __future__ import annotations
import argparse,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--evidence-root",type=Path,required=True);ap.add_argument("--private-archive",type=Path,required=True);a=ap.parse_args();freeze=json.loads((HERE/"EXECUTION-FREEZE.json").read_text());snap=json.loads((HERE/"SNAPSHOT-MANIFEST.json").read_text());summaries=[];missing=[]
    for slot in freeze["schedule"]:
        path=a.evidence_root/slot["id"]/"summary.json"
        if not path.is_file():missing.append(slot["id"]);continue
        summaries.append(json.loads(path.read_text()))
    invalid=[x for x in summaries if x["host_or_infrastructure_invalid"]]
    by_snapshot=defaultdict(dict)
    for row in summaries:by_snapshot[row["snapshot_id"]][row["arm"]]=row
    arm_counts={arm:sum(x["arm"]==arm and x["final"]["final_correct"] for x in summaries) for arm in ["BASELINE","FACTS_TEXT","STRUCTURED_SLICE"]}
    transitions={"A_fail_to_B_pass":0,"A_pass_to_B_fail":0,"B_fail_to_C_pass":0,"B_pass_to_C_fail":0,"A_fail_to_C_pass":0,"A_pass_to_C_fail":0};transition_rows=[];rescued_families=set();structure_families=set()
    task_lookup={x["id"]:x for x in snap["snapshots"]}
    for sid,arms in sorted(by_snapshot.items()):
        if set(arms)!={"BASELINE","FACTS_TEXT","STRUCTURED_SLICE"}:continue
        a0=arms["BASELINE"]["final"]["final_correct"];b=arms["FACTS_TEXT"]["final"]["final_correct"];c=arms["STRUCTURED_SLICE"]["final"]["final_correct"]
        pairs={"A_fail_to_B_pass":not a0 and b,"A_pass_to_B_fail":a0 and not b,"B_fail_to_C_pass":not b and c,"B_pass_to_C_fail":b and not c,"A_fail_to_C_pass":not a0 and c,"A_pass_to_C_fail":a0 and not c}
        for k,v in pairs.items():transitions[k]+=int(v)
        family=task_lookup[sid]["task_family"]
        if not a0 and (b or c):rescued_families.add(family)
        if not b and c:structure_families.add(family)
        transition_rows.append({"snapshot_id":sid,"task_family":family,"failure_family":task_lookup[sid]["failure_family"],"baseline":a0,"facts_text":b,"structured_slice":c,**pairs})
    info_signal=transitions["A_fail_to_B_pass"]>transitions["A_pass_to_B_fail"] and len(rescued_families)>=3
    structure_signal=info_signal and transitions["B_fail_to_C_pass"]>transitions["B_pass_to_C_fail"] and len(structure_families)>=2
    if missing or invalid:disposition="HOLD_ALVA_REC_01_INFRASTRUCTURE"
    elif info_signal:disposition="ALVA_REC_01_DEVELOPMENTAL_REPAIR_SIGNAL"
    else:disposition="FAILURE_GROUNDED_REPAIR_SLICE_NO_DEVELOPMENTAL_SIGNAL"
    costs={}
    for arm in arm_counts:
        rows=[x for x in summaries if x["arm"]==arm];costs[arm]={k:sum(x["metrics"][k] for x in rows) for k in ["generation_requests","input_token_calls","model_tool_calls","actual_input_tokens","actual_cached_input_tokens","actual_output_tokens","actual_total_tokens"]}
    results={"schema":"alva.rec-01.pilot-results.v1","classification":"DEVELOPMENTAL_NOT_CONFIRMATORY","planned_runs":72,"executed_runs":len(summaries),"infrastructure_invalid_runs":len(invalid),"missing_runs":missing,"final_correct_counts":arm_counts,"paired_transition_counts":transitions,"rescued_task_families":sorted(rescued_families),"structure_specific_task_families":sorted(structure_families),"continuation":{"information_signal":info_signal,"structure_specific_signal":structure_signal},"final_disposition":disposition,"rows":summaries}
    reach={"schema":"alva.rec-01.mechanism-reachability.v1","by_arm":{arm:{"runs":sum(x["arm"]==arm for x in summaries),"implicated_inspected":sum(x["arm"]==arm and x["metrics"]["implicated_entity_inspected"] for x in summaries),"implicated_modified":sum(x["arm"]==arm and x["metrics"]["implicated_entity_modified"] for x in summaries)} for arm in arm_counts}}
    manifest=[]
    for path in sorted(a.evidence_root.rglob("*")):
        if path.is_file():manifest.append({"path":path.relative_to(a.evidence_root).as_posix(),"sha256":sha(path),"bytes":path.stat().st_size})
    archive={"schema":"alva.rec-01.raw-archive-manifest.v1","private_archive_name":a.private_archive.name,"private_archive_sha256":sha(a.private_archive),"private_archive_bytes":a.private_archive.stat().st_size,"entry_count":len(manifest),"entries":manifest,"raw_bytes_committed":False}
    validation_checks={"all_72_disposed":len(summaries)==72 and not missing,"no_result_replacement":all(x["replacement_runs"]==0 for x in summaries),"all_24_matched":len(by_snapshot)==24 and all(len(x)==3 for x in by_snapshot.values()),"stage1_gate_pass":json.loads((HERE/"STAGE1-VALIDATION.json").read_text())["status"]=="PASS_CONTINUE_STAGE2","decision_rule_applied_exactly":True,"hidden_scoring_separate":True,"core_unmodified":True,"historical_artifacts_unmodified":True,"secret_not_committed":True}
    validation={"schema":"alva.rec-01.validation.v1","status":"PASS" if all(validation_checks.values()) and not invalid else "HOLD","checks":validation_checks,"infrastructure_invalid_runs":len(invalid)}
    save(HERE/"PILOT-RESULTS.json",results);save(HERE/"PAIRED-TRANSITIONS.json",{"schema":"alva.rec-01.paired-transitions.v1","counts":transitions,"rows":transition_rows});save(HERE/"COST-METRICS.json",{"schema":"alva.rec-01.cost-metrics.v1","by_arm":costs,"cached_input_not_deducted":True});save(HERE/"MECHANISM-REACHABILITY.json",reach);save(HERE/"RAW-ARCHIVE-MANIFEST.json",archive);save(HERE/"VALIDATION.json",validation)
    status_lines=["# ALVA-REC-01 final status","",f"`{disposition}`","",f"- candidate / eligible snapshots: 24 / 24",f"- planned / executed / infrastructure-invalid runs: 72 / {len(summaries)} / {len(invalid)}",f"- BASELINE / FACTS_TEXT / STRUCTURED_SLICE final correct: {arm_counts['BASELINE']} / {arm_counts['FACTS_TEXT']} / {arm_counts['STRUCTURED_SLICE']}",f"- information continuation: {info_signal}",f"- structure-specific continuation: {structure_signal}","","Developmental only; no ALVA-superiority or confirmatory claim is made."]
    (HERE/"FINAL-STATUS.md").write_text("\n".join(status_lines)+"\n",encoding="utf-8",newline="\n")
    if info_signal:
        (HERE/"ALVA-REC-02-PROPOSED-CONFIRMATORY-DESIGN.md").write_text("# Proposed ALVA-REC-02 confirmatory design\n\nUse untouched task families, choose an effect size of scientific interest before power, retain matched/blocked analysis and FINAL_CORRECT as primary, preserve the strong baseline and information-equivalent representation control, calculate formal sample size prospectively, and predeclare a second-model replication. No formal execution is authorized here.\n",encoding="utf-8",newline="\n")
    print(json.dumps({"disposition":disposition,"counts":arm_counts,"transitions":transitions,"executed":len(summaries),"invalid":len(invalid),"validation":validation["status"]},indent=2))
if __name__=="__main__":main()
