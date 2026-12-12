"""Execute exactly one frozen P3-01 slot; never schedules another slot."""
import argparse, copy, hashlib, importlib.util, json, os, re, shutil, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
import urllib.error, urllib.request


HERE=Path(__file__).resolve().parent; RESEARCH=HERE.parents[1]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module


WB=load("p3_workbench",HERE/"p3_workbench.py")
DRAIN=load("p3_action_drain",HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py")
BUDGET=load("p3_budget",HERE.parent/"wf-02-common-workflow-repair"/"budget.py")


def save(path,value):
    with Path(path).open("x",encoding="utf-8",newline="\n") as h: json.dump(value,h,ensure_ascii=False,indent=2); h.write("\n")


def git(*args): return subprocess.check_output(["git","-C",str(RESEARCH),*args],text=True).strip()


def clean(): return subprocess.run(["git","-C",str(RESEARCH),"diff","--quiet"]).returncode==0 and subprocess.run(["git","-C",str(RESEARCH),"diff","--cached","--quiet"]).returncode==0 and not git("ls-files","--others","--exclude-standard")


def usage(response):
    value=response.get("usage")
    if not isinstance(value,dict): raise RuntimeError("USAGE_MISSING")
    details=value.get("input_tokens_details") or {}
    required=["input_tokens","output_tokens","total_tokens"]
    if any(type(value.get(k)) is not int for k in required): raise RuntimeError("USAGE_INCOMPLETE")
    return {"input_tokens":value["input_tokens"],"cached_input_tokens":details.get("cached_tokens",0),"output_tokens":value["output_tokens"],"total_tokens":value["total_tokens"]}


def request_body(config,history,tools):
    return {"model":config["model"],"reasoning":{"effort":config["reasoning"]},"input":history,"tools":tools,
        "parallel_tool_calls":False,"store":False,"stream":False,"background":False,"truncation":"disabled",
        "include":["reasoning.encrypted_content"],"max_output_tokens":config["limits"]["max_output_tokens"]}


def status(value): return value.get("status","UNKNOWN") if isinstance(value,dict) else "UNKNOWN"


def drain_response(response,workbench,seen,schemas,gate,metrics,ordinal,before_tokens):
    tool_index=0
    def dispatch(name,args):
        nonlocal tool_index
        pre_revision=workbench.revision
        metrics["tool_calls"]+=1; metrics["tool_counts"][name]=metrics["tool_counts"].get(name,0)+1
        answer=workbench.dispatch(name,args); terminal=None
        accepted=(name=="edit_exact" and answer.get("accepted_mutation")) or (name=="stage_exact_patch" and answer.get("ok") and answer.get("staged"))
        if name=="stage_exact_patch" and answer.get("ok"):
            metrics["staged_edits"]+=1; metrics["automatic_transaction_checks"]+=1
            if answer["immediate_transaction_check"]["status"]=="FAIL":metrics["automatic_transaction_check_failures"]+=1
        if name=="commit_change":
            metrics["commit_attempts"]+=1
            if answer.get("ok"):metrics["successful_commits"]+=1
        if accepted:
            metrics["accepted_mutations"]+=1
            if metrics["first_accepted_mutation"] is None: metrics["first_accepted_mutation"]={"request_ordinal":ordinal,"actual_tokens_before_request":before_tokens,"actual_tokens_before_dispatch":metrics["actual_total_tokens"]}
            if workbench.perturbation_spec and not workbench.perturbation_applied:
                event=workbench.apply_perturbation_once(); answer={**answer,"concurrent_perturbation":event,"current_authoritative_revision":workbench.revision}
                metrics["perturbation_events"].append(event); terminal="PERTURBATION_ACTION_TAIL_STOP"
        elif name in {"edit_exact","stage_exact_patch"}: metrics["rejected_mutations"]+=1
        if answer.get("ok") is False:metrics["ordinary_tool_failures"]+=1
        if name=="finish" and answer.get("ok"):terminal="MODEL_FINISHED"
        if accepted and args.get("revision",args.get("base_revision")) not in {None,pre_revision}:
            metrics["accepted_stale_write"]=True
        tool_index+=1; return answer,terminal
    return DRAIN.drain_completed_response(response,dispatch,seen,schemas,gate)


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--private-root",type=Path,required=True); ap.add_argument("--credential-file",type=Path,required=True); ap.add_argument("--slot",required=True); ap.add_argument("--evidence",type=Path,required=True)
    args=ap.parse_args(); config=json.loads((HERE/"CONFIG.json").read_text()); slots={x["id"]:x for x in config["execution_order"]}
    if args.slot not in slots:raise RuntimeError("UNKNOWN_FROZEN_SLOT")
    if not clean() or git("rev-parse","HEAD")!=git("rev-parse","origin/"+config["branch"]):raise RuntimeError("RESEARCH_NOT_CLEAN_OR_PUSHED")
    if subprocess.run(["git","-C",str(RESEARCH),"merge-base","--is-ancestor",config["research_start"],"HEAD"]).returncode:raise RuntimeError("RESEARCH_START_NOT_ANCESTOR")
    freeze=json.loads((HERE/"EXECUTION-FREEZE.json").read_text())
    for name,item in freeze["research_bindings"].items():
        if hashlib.sha256((RESEARCH/name).read_bytes()).hexdigest()!=item["sha256"]:raise RuntimeError("RESEARCH_BINDING_MISMATCH:"+name)
    private_freeze=args.private_root/"G1-FREEZE-MANIFEST.json"
    if hashlib.sha256(private_freeze.read_bytes()).hexdigest()!=freeze["aggregate_private_freeze_manifest_sha256"]:raise RuntimeError("PRIVATE_FREEZE_MISMATCH")
    match=re.search(r"sk-[A-Za-z0-9_-]+",args.credential_file.read_text())
    if not match:raise RuntimeError("CREDENTIAL_NOT_FOUND")
    evidence=args.evidence; evidence.mkdir(mode=0o700); slot=slots[args.slot]; task_root=args.private_root/"frozen"/slot["task"]
    workspace=evidence/"workspace"; host=WB.Workbench(slot["arm"],task_root/"baseline",task_root,workspace,args.private_root/"evaluate.py")
    initial_revision=host.revision; tools=host.tools(); schemas={x["name"]:x["parameters"] for x in tools}
    system=(HERE/"SYSTEM-PROMPT.txt").read_text()+("\nS0 mutations publish each accepted exact edit directly to authoritative Python source.\n" if slot["arm"]=="S0" else "\nS1 changes use begin_change, one or more staged exact patches, staged reads/checks/diff, and commit_change. Failed staged checks do not roll back the stage.\n")
    task_text=(task_root/"TASK.md").read_text()
    history=[{"role":"system","content":system},{"role":"user","content":task_text+f"\nInitial source revision: {initial_revision}\n"}]
    metrics={"generation_requests":0,"input_token_counter_calls":0,"tool_calls":0,"tool_counts":{},"accepted_mutations":0,"rejected_mutations":0,"staged_edits":0,"automatic_transaction_checks":0,"automatic_transaction_check_failures":0,"commit_attempts":0,"successful_commits":0,"ordinary_tool_failures":0,"accepted_stale_write":False,"actual_input_tokens":0,"actual_cached_input_tokens":0,"actual_output_tokens":0,"actual_total_tokens":0,"first_accepted_mutation":None,"perturbation_events":[]}
    identity={**slot,"classification":config["classification"],"started_at":datetime.now(timezone.utc).isoformat(),"initial_revision":initial_revision,
        "public_task_sha256":hashlib.sha256((task_root/"TASK.md").read_bytes()).hexdigest(),"tool_schema_sha256":hashlib.sha256(BUDGET.canonical_bytes(tools)).hexdigest(),"tools":tools}
    save(evidence/"identity.json",identity); counter=BUDGET.InputTokenCounter(config["input_token_counter"]["endpoint"],config["input_token_counter"]["estimate_bytes_per_token"],config["input_token_counter"]["timeout_seconds"])
    seen=set(); stop=None; started=time.monotonic()
    for ordinal in range(1,config["limits"]["max_generation_requests"]+1):
        if time.monotonic()-started>=config["limits"]["wall_seconds"]:stop="WALL_CAP";break
        if metrics["tool_calls"]>=config["limits"]["max_tool_calls"]:stop="TOOL_CAP";break
        body=request_body(config,history,tools); wire=BUDGET.canonical_bytes(body)
        if len(wire)>config["limits"]["max_request_bytes"]:stop="REQUEST_BYTES_CAP";break
        counted=counter.count(body,match.group()); metrics["input_token_counter_calls"]=counter.external_calls; save(evidence/f"input-count-{ordinal:02d}.json",counted)
        admission=BUDGET.request_admission(len(wire),counted["input_tokens"],metrics["actual_total_tokens"],config["limits"]["max_output_tokens"],config["limits"]["max_request_bytes"],config["limits"]["total_token_budget"]); save(evidence/f"admission-{ordinal:02d}.json",admission)
        if not admission["admitted"]:stop=admission["reasons"][0];break
        save(evidence/f"request-{ordinal:02d}.json",body); before=metrics["actual_total_tokens"]; metrics["generation_requests"]+=1
        req=urllib.request.Request(config["responses_endpoint"],data=wire,headers={"Authorization":"Bearer "+match.group(),"Content-Type":"application/json"})
        try:
            remaining=config["limits"]["wall_seconds"]-(time.monotonic()-started)
            with urllib.request.urlopen(req,timeout=min(config["limits"]["request_timeout_seconds"],remaining)) as stream:raw=stream.read()
            (evidence/f"response-{ordinal:02d}.json").write_bytes(raw); response=json.loads(raw); actual=usage(response)
            for key,target in [("input_tokens","actual_input_tokens"),("cached_input_tokens","actual_cached_input_tokens"),("output_tokens","actual_output_tokens"),("total_tokens","actual_total_tokens")]:metrics[target]+=actual[key]
            save(evidence/f"response-accounting-{ordinal:02d}.json",{"usage":actual,"request_utf8_bytes":len(wire),"response_sha256":hashlib.sha256(raw).hexdigest(),"response_id":response.get("id"),"model":response.get("model")})
        except Exception as exc:
            save(evidence/f"provider-error-{ordinal:02d}.json",{"type":type(exc).__name__,"message":str(exc)});stop="PROVIDER_OR_USAGE_HOLD";break
        if not str(response.get("model","")).startswith(config["model"]):stop="MODEL_IDENTITY_HOLD";break
        if response.get("status")=="completed":history.extend(copy.deepcopy(response.get("output",[])))
        def gate():
            if metrics["tool_calls"]>=config["limits"]["max_tool_calls"]:return "TOOL_CAP"
            if time.monotonic()-started>=config["limits"]["wall_seconds"]:return "WALL_CAP"
            return None
        drained=drain_response(response,host,seen,schemas,gate,metrics,ordinal,before)
        for index,record in enumerate(drained["records"]):
            rendered=json.dumps(record["response"],ensure_ascii=False); save(evidence/f"tool-{ordinal:02d}-{index:02d}.json",{**record,"delivered_utf8_bytes":len(rendered.encode())})
            history.append({"type":"function_call_output","call_id":record["call"]["call_id"],"output":rendered})
        if drained["stop"]=="PERTURBATION_ACTION_TAIL_STOP":continue
        if drained["stop"]:stop=drained["stop"];break
        if not drained["records"]:stop="MODEL_STOP";break
    final_revision=host.revision; check=host.dispatch("check",{"revision":final_revision}); tested=host.dispatch("test",{"revision":final_revision})
    save(evidence/"final-check.json",check);save(evidence/"final-test.json",tested)
    suites=tested.get("result",{}) if tested.get("ok") else {}; task_status=status(suites.get("task")); regression_status=status(suites.get("regression")); fact_status=status(suites.get("concurrent_fact")) if host.perturbation_spec else None
    check_status=status(check.get("result")); recovery=None if not host.perturbation_spec else task_status==regression_status==fact_status==check_status=="PASS"
    lost_update=None if not host.perturbation_spec else fact_status!="PASS"
    invalid_integration=check_status!="PASS" or (host.perturbation_spec is not None and fact_status!="PASS")
    summary={**slot,"classification":config["classification"],"initial_revision":initial_revision,"final_revision":final_revision,"stop_reason":stop,"metrics":metrics,
        "final_task_correctness":task_status,"regression_correctness":regression_status,"accepted_stale_write":metrics["accepted_stale_write"],
        "partial_application":False,"invalid_integration":invalid_integration,"recovery_success":recovery,"concurrent_fact":fact_status,"lost_update":lost_update,
        "perturbation_event":host.perturbation_event,"final_check":check_status,"host_or_adapter_defect":stop in {"PROVIDER_OR_USAGE_HOLD","MODEL_IDENTITY_HOLD","HOST_ADAPTER_EXCEPTION_HOLD"} or "INFRASTRUCTURE_HOLD" in {task_status,regression_status,fact_status},"model_generation_calls":metrics["generation_requests"],"automatic_retries":0,"replacement_runs":0}
    save(evidence/"summary.json",summary);print(json.dumps(summary,indent=2))


if __name__=="__main__":main()
