"""Execute exactly one frozen ALVA-REC-01 arm from a repair snapshot."""
from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,re,time,urllib.error,urllib.request
from datetime import datetime,timezone
from pathlib import Path
from host import RepairHost

HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
DRAIN=load("rec01_drain",HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py")
BUDGET=load("rec01_budget",HERE.parent/"wf-02-common-workflow-repair"/"budget.py")
def save(path,value):
    with Path(path).open("x",encoding="utf-8",newline="\n") as f:json.dump(value,f,ensure_ascii=False,indent=2,sort_keys=True);f.write("\n")
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def usage(response):
    value=response.get("usage");details=(value or {}).get("input_tokens_details") or {}
    if not isinstance(value,dict) or any(type(value.get(k)) is not int for k in ["input_tokens","output_tokens","total_tokens"]):raise RuntimeError("USAGE_MISSING")
    return {"input_tokens":value["input_tokens"],"cached_input_tokens":details.get("cached_tokens",0),"output_tokens":value["output_tokens"],"total_tokens":value["total_tokens"]}
def response_body(cfg,history,tools):
    return {"model":cfg["model"],"reasoning":{"effort":cfg["reasoning"]},"input":history,"tools":tools,"parallel_tool_calls":False,"store":False,"stream":False,"background":False,"truncation":"disabled","include":["reasoning.encrypted_content"],"max_output_tokens":cfg["limits"]["max_output_tokens"]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);ap.add_argument("--credential-file",type=Path,required=True);ap.add_argument("--slot",required=True);ap.add_argument("--evidence",type=Path,required=True);a=ap.parse_args()
    cfg=json.loads((HERE/"EXECUTION-SPEC.json").read_text());freeze=json.loads((HERE/"EXECUTION-FREEZE.json").read_text());slot=next((x for x in freeze["schedule"] if x["id"]==a.slot),None)
    if slot is None:raise RuntimeError("UNKNOWN_SLOT")
    for name,path in freeze["runtime_bindings"].items():
        if sha(RESEARCH/path["path"])!=path["sha256"]:raise RuntimeError("RUNTIME_BINDING_MISMATCH:"+name)
    if sha(a.private_root/"PRIVATE-SNAPSHOT-FREEZE.json")!=freeze["private_snapshot_freeze_sha256"]:raise RuntimeError("PRIVATE_FREEZE_MISMATCH")
    key=re.search(r"sk-[A-Za-z0-9_-]+",a.credential_file.read_text(encoding="utf-8"));
    if not key:raise RuntimeError("CREDENTIAL_NOT_FOUND")
    task=a.private_root/slot["snapshot_id"];ev=a.evidence;ev.mkdir(parents=True,mode=0o700)
    host=RepairHost(task/"baseline",ev/"workspace",task/"PUBLIC-VERIFIER.py",task/"HIDDEN-ACCEPTANCE.py",task/"REGRESSION.py");initial=host.revision;tools=host.tools()
    common=(task/"SNAPSHOT-COMMON.txt").read_text(encoding="utf-8");extra=""
    if slot["arm"]=="FACTS_TEXT":extra="\n"+(task/"FACTS-TEXT.txt").read_text(encoding="utf-8")
    elif slot["arm"]=="STRUCTURED_SLICE":extra="\n"+(task/"STRUCTURED-SLICE.json.txt").read_text(encoding="utf-8")
    history=[{"role":"system","content":(HERE/"SYSTEM-PROMPT.txt").read_text(encoding="utf-8")},{"role":"user","content":common+extra}]
    metrics={"generation_requests":0,"input_token_calls":0,"model_tool_calls":0,"tool_counts":{},"accepted_edits":0,"failed_edits":0,"first_relevant_edit_request":None,"public_check_transitions":[],"public_verifier_transitions":[],"actual_input_tokens":0,"actual_cached_input_tokens":0,"actual_output_tokens":0,"actual_total_tokens":0,"implicated_entity_inspected":False,"implicated_entity_modified":False}
    slice_obj=json.loads((task/"REPAIR-SLICE.json").read_text());locations={x["path"] for x in slice_obj["localization"]["relevant_source_locations"]}
    save(ev/"identity.json",{**slot,"started_at":datetime.now(timezone.utc).isoformat(),"initial_revision":initial,"common_snapshot_sha256":sha(task/"SNAPSHOT-COMMON.txt"),"treatment_sha256":None if slot["arm"]=="BASELINE" else sha(task/("FACTS-TEXT.txt" if slot["arm"]=="FACTS_TEXT" else "STRUCTURED-SLICE.json.txt")),"tool_schema_sha256":hashlib.sha256(BUDGET.canonical_bytes(tools)).hexdigest()})
    counter=BUDGET.InputTokenCounter(cfg["input_token_counter"]["endpoint"],cfg["input_token_counter"]["estimate_bytes_per_token"],cfg["input_token_counter"]["timeout_seconds"]);seen=set();started=time.monotonic();stop=None
    for ordinal in range(1,cfg["limits"]["max_generation_requests"]+1):
        if time.monotonic()-started>=cfg["limits"]["wall_seconds"]:stop="WALL_CAP";break
        body=response_body(cfg,history,tools);wire=BUDGET.canonical_bytes(body)
        counted=counter.count(body,key.group());metrics["input_token_calls"]=counter.external_calls;save(ev/f"input-count-{ordinal:02d}.json",counted)
        admission=BUDGET.request_admission(len(wire),counted["input_tokens"],metrics["actual_total_tokens"],cfg["limits"]["max_output_tokens"],cfg["limits"]["max_request_bytes"],cfg["limits"]["total_provider_tokens"]);save(ev/f"admission-{ordinal:02d}.json",admission)
        if not admission["admitted"]:stop=admission["reasons"][0];break
        save(ev/f"request-{ordinal:02d}.json",body);metrics["generation_requests"]+=1;request=urllib.request.Request(cfg["responses_endpoint"],data=wire,headers={"Authorization":"Bearer "+key.group(),"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(request,timeout=min(cfg["limits"]["request_timeout_seconds"],max(1,cfg["limits"]["wall_seconds"]-(time.monotonic()-started)))) as stream:raw=stream.read()
            (ev/f"response-{ordinal:02d}.json").write_bytes(raw);response=json.loads(raw);u=usage(response)
        except urllib.error.HTTPError as exc:
            raw=exc.read();(ev/f"provider-error-{ordinal:02d}.bin").write_bytes(raw);save(ev/f"provider-error-{ordinal:02d}.json",{"type":"HTTPError","status":exc.code,"raw_sha256":hashlib.sha256(raw).hexdigest()});stop="PROVIDER_PROMPT_REJECTED" if exc.code==400 and b"invalid_prompt" in raw else "PROVIDER_TRANSPORT_HOLD";break
        except Exception as exc:save(ev/f"provider-error-{ordinal:02d}.json",{"type":type(exc).__name__,"message":str(exc)});stop="PROVIDER_OR_USAGE_HOLD";break
        for source,target in [("input_tokens","actual_input_tokens"),("cached_input_tokens","actual_cached_input_tokens"),("output_tokens","actual_output_tokens"),("total_tokens","actual_total_tokens")]:metrics[target]+=u[source]
        save(ev/f"response-accounting-{ordinal:02d}.json",{"usage":u,"request_utf8_bytes":len(wire),"response_sha256":hashlib.sha256(raw).hexdigest(),"response_id":response.get("id"),"model":response.get("model")})
        if response.get("status")=="completed":history.extend(copy.deepcopy(response.get("output",[])))
        schemas={x["name"]:x["parameters"] for x in tools}
        def gate():
            if metrics["model_tool_calls"]>=cfg["limits"]["max_model_tool_calls"]:return "TOOL_CAP"
            if time.monotonic()-started>=cfg["limits"]["wall_seconds"]:return "WALL_CAP"
        def dispatch(name,args):
            metrics["model_tool_calls"]+=1;metrics["tool_counts"][name]=metrics["tool_counts"].get(name,0)+1
            if name=="read" and args.get("path") in locations:metrics["implicated_entity_inspected"]=True
            before=host.revision;answer=host.dispatch(name,args);terminal=None
            if name=="edit_exact":
                if answer.get("accepted_mutation"):
                    metrics["accepted_edits"]+=1
                    if args.get("path") in locations:
                        metrics["implicated_entity_modified"]=True
                        if metrics["first_relevant_edit_request"] is None:metrics["first_relevant_edit_request"]=ordinal
                else:metrics["failed_edits"]+=1
            if name=="check" and answer.get("ok"):metrics["public_check_transitions"].append({"request":ordinal,"revision":host.revision,"status":answer["result"]["status"]})
            if name=="test" and answer.get("ok"):metrics["public_verifier_transitions"].append({"request":ordinal,"revision":host.revision,"status":answer["result"]["public"]["status"]})
            if answer.get("error",{}).get("code")=="STALE_REVISION":terminal="STALE_CONFLICT"
            if name=="finish" and answer.get("ok"):terminal="MODEL_FINISHED"
            return answer,terminal
        drained=DRAIN.drain_completed_response(response,dispatch,seen,schemas,gate)
        for index,record in enumerate(drained["records"]):
            rendered=json.dumps(record["response"],sort_keys=True,ensure_ascii=False);save(ev/f"tool-{ordinal:02d}-{index:02d}.json",record);history.append({"type":"function_call_output","call_id":record["call"]["call_id"],"output":rendered})
        if drained["stop"]:stop=drained["stop"];break
        if not drained["records"]:stop="MODEL_STOP";break
    if stop is None:stop="MAX_GENERATION_REQUESTS"
    infrastructure_invalid=stop in {"PROVIDER_TRANSPORT_HOLD","PROVIDER_OR_USAGE_HOLD","HOST_ADAPTER_EXCEPTION_HOLD"}
    save(ev/"mechanical-status.json",{**slot,"stop_reason":stop,"generation_requests":metrics["generation_requests"],"input_token_calls":metrics["input_token_calls"],"model_tool_calls":metrics["model_tool_calls"],"infrastructure_invalid":infrastructure_invalid,"completed_at":datetime.now(timezone.utc).isoformat()})
    final=host.final_evaluate();summary={**slot,"initial_revision":initial,"final_revision":host.revision,"stop_reason":stop,"metrics":metrics,"final":final,"repair_closure":final["check"]["status"]=="PASS" and final["public"]["status"]=="PASS","host_or_infrastructure_invalid":infrastructure_invalid,"automatic_retries":0,"replacement_runs":0}
    save(ev/"final-host-only.json",final);save(ev/"summary.json",summary);print(json.dumps({"id":slot["id"],"stop":stop,"final_correct":final["final_correct"],"generation_requests":metrics["generation_requests"]}))
if __name__=="__main__":main()
