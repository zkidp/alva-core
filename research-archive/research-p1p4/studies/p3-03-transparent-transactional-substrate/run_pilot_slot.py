"""Run exactly one frozen P3-03 transparent-substrate pilot slot."""
from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,re,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
import urllib.request

HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
P=load("p3t_runtime",HERE/"prototype.py");DRAIN=load("p3t_drain",HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py");BUDGET=load("p3t_budget",HERE.parent/"wf-02-common-workflow-repair"/"budget.py")
def save(path,value):
 with Path(path).open("x",encoding="utf-8",newline="\n") as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write("\n")
def git(*args):return subprocess.check_output(["git","-C",str(RESEARCH),*args],text=True).strip()
def clean():return not git("status","--porcelain")
def usage(response):
 value=response.get("usage");details=(value or {}).get("input_tokens_details") or {}
 if not isinstance(value,dict) or any(type(value.get(k))is not int for k in ["input_tokens","output_tokens","total_tokens"]):raise RuntimeError("USAGE_MISSING_OR_INCOMPLETE")
 return {"input_tokens":value["input_tokens"],"cached_input_tokens":details.get("cached_tokens",0),"output_tokens":value["output_tokens"],"total_tokens":value["total_tokens"]}
def request_body(config,history):return {"model":config["model"],"reasoning":{"effort":config["reasoning"]},"input":history,"tools":P.TOOLS,"parallel_tool_calls":False,"store":False,"stream":False,"background":False,"truncation":"disabled","include":["reasoning.encrypted_content"],"max_output_tokens":config["limits"]["max_output_tokens"]}
def run_private(evaluator,source,spec):
 r=subprocess.run([sys.executable,"-B",str(evaluator),"--source",str(source),"--spec",str(spec)],capture_output=True,text=True,timeout=60)
 if r.returncode:raise RuntimeError("PRIVATE_EVALUATOR_HOLD:"+r.stderr)
 return json.loads(r.stdout)
def fact(task_root,source):
 path=task_root/"concurrent-fact.json"
 if not path.exists():return None
 spec=json.loads(path.read_text());return {"status":"PASS" if spec["contains"] in (source/spec["path"]).read_text() else "FAIL","fact_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
def apply_perturbation(host,task_root):
 spec=json.loads((task_root/"PERTURBATION.json").read_text());path=spec["replace_exact_path"];before=host.authoritative_revision
 old=(task_root/"baseline"/path).read_text();new=(task_root/"concurrent"/path).read_text()
 if host.arm=="S1":result=host.external_exact_edit(path,old,new)
 else:
  target=host.source/path
  if not target.is_file():result={"ok":False,"error":"PERTURBATION_PATH_MISSING"}
  elif target.read_text()!=old:result={"ok":False,"error":"PERTURBATION_PRECONDITION_FAILED"}
  else:target.write_text(new,newline="");result={"ok":True,"revision":host.authoritative_revision}
 if not result.get("ok"):raise RuntimeError("FROZEN_PERTURBATION_HOLD:"+str(result))
 return {"trigger":spec["trigger"],"path":path,"before_authoritative_revision":before,"after_authoritative_revision":host.authoritative_revision,"perturbation_sha256":hashlib.sha256((task_root/"PERTURBATION.json").read_bytes()).hexdigest(),"concurrent_tree_sha256":P.source_revision(task_root/"concurrent")}
def status(x):return x.get("status","UNKNOWN") if isinstance(x,dict) else "UNKNOWN"

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);ap.add_argument("--credential-file",type=Path,required=True);ap.add_argument("--slot",required=True);ap.add_argument("--evidence",type=Path,required=True);a=ap.parse_args()
 config=json.loads((HERE/"EXECUTION-CONFIG.json").read_text());slots={x["id"]:x for x in config["schedule"]}
 if a.slot not in slots:raise RuntimeError("UNKNOWN_SLOT")
 if not clean() or git("rev-parse","HEAD")!=git("rev-parse","origin/"+config["branch"]):raise RuntimeError("RESEARCH_NOT_CLEAN_OR_PUSHED")
 freeze=json.loads((HERE/"P3-03-EXECUTION-FREEZE.json").read_text())
 for name,item in freeze["research_bindings"].items():
  if hashlib.sha256((RESEARCH/name).read_bytes()).hexdigest()!=item["sha256"]:raise RuntimeError("RESEARCH_BINDING_MISMATCH:"+name)
 if hashlib.sha256((a.private_root/"PRIVATE-FREEZE.json").read_bytes()).hexdigest()!=freeze["private_aggregate_sha256"]:raise RuntimeError("PRIVATE_FREEZE_MISMATCH")
 key=re.search(r"sk-[A-Za-z0-9_-]+",a.credential_file.read_text())
 if not key:raise RuntimeError("CREDENTIAL_NOT_FOUND")
 slot=slots[a.slot];task=a.private_root/"frozen"/slot["task"];evidence=a.evidence;evidence.mkdir(mode=0o700)
 evaluator=a.private_root/"evaluate.py"
 def tester(source):return {"task":run_private(evaluator,source,task/"acceptance.json"),"regression":run_private(evaluator,source,task/"regression.json"),**({"concurrent_fact":fact(task,source)} if (task/"concurrent-fact.json").exists() else {})}
 host=P.Host(slot["arm"],task/"baseline",evidence/"workspace",tester);initial=host.authoritative_revision
 prompt=(HERE/"SYSTEM-PROMPT.txt").read_text();history=[{"role":"system","content":prompt},{"role":"user","content":(task/"TASK.md").read_text()+f"\nInitial source revision: {host.revision}\n"}]
 metrics={"generation_requests":0,"input_token_calls":0,"model_tool_calls":0,"tool_counts":{},"accepted_edits":0,"rejected_edits":0,"automatic_post_edit_checks":0,"automatic_post_edit_check_failures":0,"first_accepted_edit":None,"actual_input_tokens":0,"actual_cached_input_tokens":0,"actual_output_tokens":0,"actual_total_tokens":0,"visible_substrate_specific_failures":[],"automatic_replay_attempts":0,"automatic_replay_successes":0,"explicit_transaction_lifecycle_calls":0,"perturbation_events":[]}
 save(evidence/"identity.json",{**slot,"started_at":datetime.now(timezone.utc).isoformat(),"initial_authoritative_revision":initial,"public_task_sha256":hashlib.sha256((task/"TASK.md").read_bytes()).hexdigest(),"tool_schema_sha256":hashlib.sha256(P.canonical(P.TOOLS)).hexdigest()})
 counter=BUDGET.InputTokenCounter(config["input_token_counter"]["endpoint"],config["input_token_counter"]["estimate_bytes_per_token"],config["input_token_counter"]["timeout_seconds"]);seen=set();started=time.monotonic();stop=None;perturbed=False;task_fail_seen=False
 for ordinal in range(1,config["limits"]["max_generation_requests"]+1):
  if time.monotonic()-started>=config["limits"]["wall_seconds"]:stop="WALL_CAP";break
  if metrics["model_tool_calls"]>=config["limits"]["max_model_tool_calls"]:stop="TOOL_CAP";break
  body=request_body(config,history);wire=BUDGET.canonical_bytes(body)
  if len(wire)>config["limits"]["max_request_bytes"]:stop="REQUEST_BYTES_CAP";break
  counted=counter.count(body,key.group());metrics["input_token_calls"]=counter.external_calls;save(evidence/f"input-count-{ordinal:02d}.json",counted)
  admission=BUDGET.request_admission(len(wire),counted["input_tokens"],metrics["actual_total_tokens"],config["limits"]["max_output_tokens"],config["limits"]["max_request_bytes"],config["limits"]["total_provider_tokens"]);save(evidence/f"admission-{ordinal:02d}.json",admission)
  if not admission["admitted"]:stop=admission["reasons"][0];break
  save(evidence/f"request-{ordinal:02d}.json",body);before_tokens=metrics["actual_total_tokens"];metrics["generation_requests"]+=1
  request=urllib.request.Request(config["responses_endpoint"],data=wire,headers={"Authorization":"Bearer "+key.group(),"Content-Type":"application/json"})
  try:
   remaining=config["limits"]["wall_seconds"]-(time.monotonic()-started)
   with urllib.request.urlopen(request,timeout=min(config["limits"]["request_timeout_seconds"],remaining)) as stream:raw=stream.read()
   (evidence/f"response-{ordinal:02d}.json").write_bytes(raw);response=json.loads(raw);u=usage(response)
   for source,target in [("input_tokens","actual_input_tokens"),("cached_input_tokens","actual_cached_input_tokens"),("output_tokens","actual_output_tokens"),("total_tokens","actual_total_tokens")]:metrics[target]+=u[source]
   save(evidence/f"response-accounting-{ordinal:02d}.json",{"usage":u,"request_utf8_bytes":len(wire),"response_sha256":hashlib.sha256(raw).hexdigest(),"response_id":response.get("id"),"model":response.get("model")})
  except Exception as exc:save(evidence/f"provider-error-{ordinal:02d}.json",{"type":type(exc).__name__,"message":str(exc)});stop="PROVIDER_OR_USAGE_HOLD";break
  if not str(response.get("model","")).startswith(config["model"]):stop="MODEL_IDENTITY_HOLD";break
  if response.get("status")=="completed":history.extend(copy.deepcopy(response.get("output",[])))
  schemas={x["name"]:x["parameters"] for x in P.TOOLS}
  def gate():
   if metrics["model_tool_calls"]>=config["limits"]["max_model_tool_calls"]:return "TOOL_CAP"
   if time.monotonic()-started>=config["limits"]["wall_seconds"]:return "WALL_CAP"
  def dispatch(name,args):
   nonlocal perturbed,task_fail_seen
   metrics["model_tool_calls"]+=1;metrics["tool_counts"][name]=metrics["tool_counts"].get(name,0)+1
   had_stage=slot["arm"]=="S1" and host.staging is not None;base_stale=had_stage and host.base_revision!=host.authoritative_revision
   answer=host.dispatch(name,args);terminal=None
   accepted=name=="edit_exact" and answer.get("accepted_mutation")
   if name=="edit_exact":
    if accepted:
     metrics["accepted_edits"]+=1;metrics["automatic_post_edit_checks"]+=1
     if answer["post_edit_check"]["status"]=="FAIL":metrics["automatic_post_edit_check_failures"]+=1
     if metrics["first_accepted_edit"] is None:metrics["first_accepted_edit"]={"request_ordinal":ordinal,"actual_tokens_before_request":before_tokens,"actual_tokens_before_dispatch":metrics["actual_total_tokens"]}
     if (task/"PERTURBATION.json").exists() and not perturbed:
      event=apply_perturbation(host,task);perturbed=True;metrics["perturbation_events"].append(event);answer["revision"]=host.revision;terminal="PERTURBATION_ACTION_TAIL_STOP"
    else:metrics["rejected_edits"]+=1
   if base_stale and name in {"check","test","finish"}:metrics["automatic_replay_attempts"]+=1
   if base_stale and answer.get("ok") and host.staging is None:metrics["automatic_replay_successes"]+=1
   if answer.get("error") in {"STALE_CONFLICT","STAGED_INTEGRITY_ERROR"}:metrics["visible_substrate_specific_failures"].append({"request_ordinal":ordinal,"tool":name,"error":answer["error"]});terminal="STALE_CONFLICT_ACTION_TAIL_STOP" if answer["error"]=="STALE_CONFLICT" else "STAGED_INTEGRITY_HOLD"
   if name=="test" and answer.get("ok") and status(answer.get("result",{}).get("task"))=="FAIL":task_fail_seen=True
   if name=="finish" and answer.get("ok"):terminal="MODEL_FINISHED"
   return answer,terminal
  drained=DRAIN.drain_completed_response(response,dispatch,seen,schemas,gate)
  for index,record in enumerate(drained["records"]):
   rendered=json.dumps(record["response"],ensure_ascii=False);save(evidence/f"tool-{ordinal:02d}-{index:02d}.json",{**record,"delivered_utf8_bytes":len(rendered.encode())});history.append({"type":"function_call_output","call_id":record["call"]["call_id"],"output":rendered})
  if drained["stop"]=="PERTURBATION_ACTION_TAIL_STOP":continue
  if drained["stop"]:stop=drained["stop"];break
  if not drained["records"]:stop="MODEL_STOP";break
 if stop is None and metrics["generation_requests"]==config["limits"]["max_generation_requests"]:stop="MAX_GENERATION_REQUESTS"
 authoritative=host.source if slot["arm"]=="S0" else host.store.source;final_revision=host.authoritative_revision;check=P.python_check(authoritative);suites=tester(authoritative);task_status=status(suites["task"]);reg_status=status(suites["regression"]);fact_status=status(suites.get("concurrent_fact")) if (task/"concurrent-fact.json").exists() else None
 recovery=None if fact_status is None else task_status==reg_status==fact_status==check["status"]=="PASS";lost=None if fact_status is None else fact_status!="PASS"
 save(evidence/"final-check.json",check);save(evidence/"final-test.json",suites)
 summary={**slot,"initial_authoritative_revision":initial,"final_authoritative_revision":final_revision,"visible_final_revision":host.revision,"unpublished_staged_work":slot["arm"]=="S1" and host.staging is not None,"stop_reason":stop,"metrics":metrics,"final_task_correctness":task_status,"regression_correctness":reg_status,"recovery_success":recovery,"accepted_stale_write":False,"partial_publication":False,"invalid_integration":check["status"]!="PASS" or lost is True,"lost_update":lost,"concurrent_fact":fact_status,"visible_substrate_burden":bool(metrics["visible_substrate_specific_failures"]),"host_or_adapter_defect":stop in {"PROVIDER_OR_USAGE_HOLD","MODEL_IDENTITY_HOLD","HOST_ADAPTER_EXCEPTION_HOLD","STAGED_INTEGRITY_HOLD"},"automatic_retries":0,"replacement_runs":0,"extra_runs":0}
 save(evidence/"summary.json",summary);print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
