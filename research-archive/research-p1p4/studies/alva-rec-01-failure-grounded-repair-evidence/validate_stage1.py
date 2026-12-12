"""Validate Stage 1 mechanics without reading arm correctness."""
from __future__ import annotations
import argparse,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--evidence-root",type=Path,required=True);a=ap.parse_args();freeze=json.loads((HERE/"EXECUTION-FREEZE.json").read_text());slots=[x for x in freeze["schedule"] if x["stage"]==1];rows=[]
    for slot in slots:
        root=a.evidence_root/slot["id"];identity=root/"identity.json";mechanical=root/"mechanical-status.json"
        row={"id":slot["id"],"identity_present":identity.is_file(),"mechanical_status_present":mechanical.is_file(),"summary_correctness_not_read":True}
        if mechanical.is_file():
            status=json.loads(mechanical.read_text());row.update({"stop_reason":status["stop_reason"],"generation_requests":status["generation_requests"],"model_tool_calls":status["model_tool_calls"],"infrastructure_invalid":status["infrastructure_invalid"],"recognized_disposition":status["stop_reason"] in {"MODEL_FINISHED","MODEL_STOP","MAX_GENERATION_REQUESTS","TOKEN_ADMISSION_CAP","REQUEST_BYTES_CAP","TOOL_CAP","WALL_CAP","PROVIDER_PROMPT_REJECTED","STALE_CONFLICT"}})
        rows.append(row)
    checks={"twelve_stage1_slots":len(rows)==12,"all_disposed":all(x["identity_present"] and x["mechanical_status_present"] for x in rows),"no_common_infrastructure_invalid":all(not x.get("infrastructure_invalid",True) for x in rows),"all_dispositions_recognized":all(x.get("recognized_disposition",False) for x in rows),"correctness_not_inspected":all(x["summary_correctness_not_read"] for x in rows)}
    result={"schema":"alva.rec-01.stage1-validation.v1","status":"PASS_CONTINUE_STAGE2" if all(checks.values()) else "HOLD_ALVA_REC_01_STAGE1_COMMON_PATH","checks":checks,"mechanical_rows":rows,"arm_correctness_inspected":False,"continuation_basis":"MECHANICAL_EXECUTION_VALIDITY_ONLY"};save(HERE/"STAGE1-VALIDATION.json",result);print(json.dumps(result,indent=2));
    if not all(checks.values()):raise SystemExit(1)
if __name__=="__main__":main()
