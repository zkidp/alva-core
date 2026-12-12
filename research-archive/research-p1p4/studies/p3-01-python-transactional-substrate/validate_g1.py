"""P3-01-G1 zero-model cross-layer and treatment-fidelity validation."""
import argparse, hashlib, importlib.util, json, platform, shutil, sys, tempfile
from pathlib import Path


HERE=Path(__file__).resolve().parent


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module


RUN=load("p3_runner_validation",HERE/"run_slot.py"); WB=RUN.WB; DRAIN=RUN.DRAIN; BUDGET=RUN.BUDGET


def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
def h(path):return hashlib.sha256(path.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
def metrics():return {"tool_calls":0,"tool_counts":{},"accepted_mutations":0,"rejected_mutations":0,"staged_edits":0,"automatic_transaction_checks":0,"automatic_transaction_check_failures":0,"commit_attempts":0,"successful_commits":0,"ordinary_tool_failures":0,"accepted_stale_write":False,"actual_total_tokens":0,"first_accepted_mutation":None,"perturbation_events":[]}
def response(*calls,status="completed"):
    return {"status":status,"output":[{"type":"function_call","call_id":cid,"name":name,"arguments":json.dumps(args)} for cid,name,args in calls]}
def drain(host,value,seen=None,gate=lambda:None,ordinal=1):return RUN.drain_response(value,host,seen if seen is not None else set(),{x["name"]:x["parameters"] for x in host.tools()},gate,metrics(),ordinal,0)


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);args=ap.parse_args()
    private=json.loads((args.private_root/"QUALIFICATION.json").read_text()); manifest=json.loads((HERE/"PRIVATE-TASK-MANIFEST.json").read_text())
    checks={}; details={}
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp); evaluator=args.private_root/"evaluate.py"
        api1=args.private_root/"frozen/P3-API-01"
        s0=WB.Workbench("S0",api1/"baseline",api1,root/"s0",evaluator); r0=s0.revision
        read=s0.dispatch("read",{"revision":r0,"path":"relaybuild/app.py","start_line":1,"line_count":20})
        search=s0.dispatch("search",{"revision":r0,"text":"handle"})
        edit=s0.dispatch("edit_exact",{"revision":r0,"path":"relaybuild/app.py","old":"def handle(req):","new":"def handle(req):\n    # prospective feasibility"})
        r1=s0.revision; diff=s0.dispatch("diff_bounded",{"revision":r1,"max_utf8_bytes":8192}); broad=s0.dispatch("diff_bounded",{"revision":r1,"max_utf8_bytes":1})
        check=s0.dispatch("check",{"revision":r1}); test=s0.dispatch("test",{"revision":r1}); finish=s0.dispatch("finish",{"text":"done"})
        checks["S0_read_search_edit_diff_check_test_finish"] = read.get("ok") and search.get("ok") and edit.get("ok") and diff.get("ok") and broad.get("error")=="TOO_BROAD" and check["result"]["status"]=="PASS" and test["result"]["regression"]["status"]=="PASS" and finish.get("ok")
        s1=WB.Workbench("S1",api1/"baseline",api1,root/"s1",evaluator); base=s1.revision
        begin=s1.dispatch("begin_change",{"base_revision":base}); tx=begin["transaction_id"]; staged=begin["staged_revision"]
        bad=s1.dispatch("stage_exact_patch",{"transaction_id":tx,"staged_revision":staged,"path":"relaybuild/app.py","old":"def handle(req):","new":"def handle(req"})
        badrev=bad["staged_revision"]; staged_read=s1.dispatch("read",{"revision":badrev,"transaction_id":tx,"path":"relaybuild/app.py","start_line":1,"line_count":20})
        repair=s1.dispatch("stage_exact_patch",{"transaction_id":tx,"staged_revision":badrev,"path":"relaybuild/app.py","old":"def handle(req","new":"def handle(req):"})
        goodrev=repair["staged_revision"]
        second=s1.dispatch("stage_exact_patch",{"transaction_id":tx,"staged_revision":goodrev,"path":"relaybuild/app.py","old":"    fn = rebuild","new":"    # second staged edit\n    fn = rebuild"})
        finalstaged=second["staged_revision"]; td=s1.dispatch("diff_bounded",{"transaction_id":tx,"staged_revision":finalstaged,"max_utf8_bytes":8192}); tb=s1.dispatch("diff_bounded",{"transaction_id":tx,"staged_revision":finalstaged,"max_utf8_bytes":1}); tc=s1.dispatch("transaction_check",{"transaction_id":tx,"staged_revision":finalstaged}); commit=s1.dispatch("commit_change",{"transaction_id":tx,"base_revision":base,"staged_revision":finalstaged})
        checks["S1_invalid_stage_repair_multiple_diff_check_atomic_commit"] = bad["immediate_transaction_check"]["status"]=="FAIL" and staged_read.get("ok") and repair["immediate_transaction_check"]["status"]=="PASS" and second["staged_edits"]==3 and td.get("ok") and tb.get("error")=="TOO_BROAD" and tc["result"]["status"]=="PASS" and commit.get("ok") and commit["publication"]=="ATOMIC_SOURCE_VERSION_POINTER_SWAP"
        api2=args.private_root/"frozen/P3-API-02"
        stale_results={}
        for arm in ["S0","S1"]:
            host=WB.Workbench(arm,api2/"baseline",api2,root/("stale-"+arm),evaluator); old=host.revision
            if arm=="S0": name="edit_exact"; arguments={"revision":old,"path":"relaybuild/app.py","old":"from .queue import enqueue","new":"# preserved writer edit\nfrom .queue import enqueue"}
            else:
                begun=host.dispatch("begin_change",{"base_revision":old}); name="stage_exact_patch"; arguments={"transaction_id":begun["transaction_id"],"staged_revision":begun["staged_revision"],"path":"relaybuild/app.py","old":"from .queue import enqueue","new":"# preserved writer edit\nfrom .queue import enqueue"}
            tail=response(("first",name,arguments),("tail","check",{"revision":old})); drained=drain(host,tail)
            once=host.apply_perturbation_once() is None; current=host.revision
            stale_arguments=dict(arguments)
            if arm=="S1":
                # Exercise the authoritative base-revision guard, rather than
                # stopping earlier on the already-consumed staged revision.
                stale_arguments["staged_revision"]=drained["records"][0]["response"]["staged_revision"]
            stale_call=response(("stale",name,stale_arguments)); stale_answer=drain(host,stale_call)["records"][0]["response"]
            if arm=="S0":
                recovered="# preserved writer edit" in (host.current_source/"relaybuild/app.py").read_text()
            else:
                nb=host.dispatch("begin_change",{"base_revision":current}); nr=host.dispatch("stage_exact_patch",{"transaction_id":nb["transaction_id"],"staged_revision":nb["staged_revision"],"path":"relaybuild/app.py","old":"from .queue import enqueue","new":"# preserved writer edit\nfrom .queue import enqueue"}); nc=host.dispatch("commit_change",{"transaction_id":nb["transaction_id"],"base_revision":current,"staged_revision":nr["staged_revision"]}); recovered=nc.get("ok")
            fact=host.dispatch("test",{"revision":host.revision})["result"]["concurrent_fact"]["status"]
            stale_results[arm]={"tail_stop":drained["stop"],"records":len(drained["records"]),"stale_error":stale_answer.get("error"),"perturb_once":once,"recovered":recovered,"fact":fact}
        checks["stale_perturbation_trigger_tail_stop_and_recovery_both_arms"] = all(x["tail_stop"]=="PERTURBATION_ACTION_TAIL_STOP" and x["records"]==1 and x["perturb_once"] and x["recovered"] and x["fact"]=="PASS" and x["stale_error"] in {"STALE_SOURCE_REVISION","STALE_BASE_REVISION"} for x in stale_results.values())
        details["stale_replay"]=stale_results
        host=WB.Workbench("S0",api1/"baseline",api1,root/"envelopes",evaluator); rev=host.revision; schemas={x["name"]:x["parameters"] for x in host.tools()}
        malformed=[("m1","edit_exact",{"revision":rev,"path":"relaybuild/app.py","old":"x"}),
            ("m2","read",{"revision":rev,"path":"relaybuild/app.py","extra":1}),
            ("m3","search",{"revision":rev,"text":3})]
        mr=RUN.drain_response(response(*malformed),host,set(),schemas,lambda:None,metrics(),1,0)
        nonobject={"status":"completed","output":[{"type":"function_call","call_id":"m4","name":"read","arguments":"[]"}]}
        nr=RUN.drain_response(nonobject,host,set(),schemas,lambda:None,metrics(),1,0)
        incomplete=RUN.drain_response({"status":"incomplete","output":[{"type":"function_call","call_id":"x","name":"revision","arguments":"{}"}]},host,set(),schemas,lambda:None,metrics(),1,0)
        seen=set(); first=RUN.drain_response(response(("dup","revision",{})),host,seen,schemas,lambda:None,metrics(),1,0); duplicate=RUN.drain_response(response(("dup","revision",{})),host,seen,schemas,lambda:None,metrics(),2,0)
        gated=RUN.drain_response(response(("g","revision",{})),host,set(),schemas,lambda:"TOOL_CAP",metrics(),1,0)
        wall_gated=RUN.drain_response(response(("w","revision",{})),host,set(),schemas,lambda:"WALL_TIME_CAP",metrics(),1,0)
        cancelled=RUN.drain_response(response(("c","revision",{})),host,set(),schemas,lambda:"CANCELLED",metrics(),1,0)
        exact_reject=host.dispatch("edit_exact",{"revision":rev,"path":"relaybuild/app.py","old":"not present","new":"replacement"})
        class ExplodingHost:
            perturbation_spec=None
            def dispatch(self,name,args): raise RuntimeError("synthetic internal host fault")
        unexpected=RUN.drain_response(response(("boom","revision",{})),ExplodingHost(),set(),schemas,lambda:None,metrics(),1,0)
        errors=[x["response"].get("result",{}).get("error") for x in mr["records"]]+[nr["records"][0]["response"].get("result",{}).get("error")]
        checks["argument_envelopes_ordinary"] = errors==["MISSING_REQUIRED_ARGUMENT","UNKNOWN_ARGUMENT","INVALID_ARGUMENT_TYPE","NON_OBJECT_ARGUMENT_PAYLOAD"] and mr["stop"] is None and nr["stop"] is None
        checks["completed_only_duplicate_and_gate"] = incomplete["stop"]=="MODEL_RESPONSE_INCOMPLETE" and len(incomplete["records"])==0 and first["stop"] is None and duplicate["stop"]=="DUPLICATE_OR_MISSING_CALL_ID_HOLD" and gated["stop"]=="TOOL_CAP" and not gated["records"] and wall_gated["stop"]=="WALL_TIME_CAP" and cancelled["stop"]=="CANCELLED"
        checks["ordinary_exact_edit_rejection"] = exact_reject.get("error")=="EXACT_MATCH_COUNT" and exact_reject.get("actual")==0
        checks["unexpected_internal_exception_is_hold"] = unexpected["stop"]=="HOST_ADAPTER_EXCEPTION_HOLD" and len(unexpected["records"])==1
    runtime={"implementation":platform.python_implementation(),"version":platform.python_version(),"executable_sha256":hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),"minimum_satisfied":sys.version_info>=(3,11)}
    tools={"S0":{"sha256":hashlib.sha256(BUDGET.canonical_bytes(WB.S0_TOOLS)).hexdigest(),"names":[x["name"] for x in WB.S0_TOOLS]},"S1":{"sha256":hashlib.sha256(BUDGET.canonical_bytes(WB.S1_TOOLS)).hexdigest(),"names":[x["name"] for x in WB.S1_TOOLS]}}
    config=json.loads((HERE/"CONFIG.json").read_text())
    schedule=config["execution_order"]
    tasks_in_order=[]
    for row in schedule:
        if row["task"] not in tasks_in_order: tasks_in_order.append(row["task"])
    first_arms=[next(x["arm"] for x in schedule if x["task"]==task) for task in tasks_in_order]
    checks.update({"private_qualification_pass":private["status"]=="PASS","six_tasks_independently_qualified":len(private["tasks"])==6 and all(x["status"]=="PASS" for x in private["tasks"]),"runtime_python_3_11_or_newer":runtime["minimum_satisfied"],"private_manifest_hash_matches":hashlib.sha256((args.private_root/"G1-FREEZE-MANIFEST.json").read_bytes()).hexdigest()==manifest["aggregate_private_freeze_manifest_sha256"],"arm_fidelity_same_task_source_acceptance_model_and_budget":len(schedule)==12 and all({x["arm"] for x in schedule if x["task"]==task}=={"S0","S1"} for task in {x["task"] for x in schedule}) and config["model"]=="gpt-5.6-luna" and config["reasoning"]=="high","fixed_alternating_schedule":first_arms==["S0","S1","S0","S1","S0","S1"],"model_generation_calls_zero":True})
    validation={"schema":"alva.p3-01.g1-validation.v1","status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"details":details,"model_generation_calls":0,"input_token_counter_calls":0}
    save(HERE/"TOOL-SCHEMA-MANIFEST.json",tools);save(HERE/"RUNTIME-FREEZE.json",runtime);save(HERE/"G1-VALIDATION.json",validation)
    print(json.dumps(validation,indent=2,sort_keys=True));raise SystemExit(0 if validation["status"]=="PASS" else 1)


if __name__=="__main__":main()
