"""Run exactly one frozen P3-05 slot."""
from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,re,subprocess,sys,time,urllib.request
from datetime import datetime,timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
F=load("p305_feedback",HERE/"feedback.py");DRAIN=load("p305_drain",HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py");BUDGET=load("p305_budget",HERE.parent/"wf-02-common-workflow-repair"/"budget.py")
def save(path,value):
 with Path(path).open("x",encoding="utf-8",newline="\n") as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write("\n")
def git(*args):return subprocess.check_output(["git","-C",str(RESEARCH),*args],text=True).strip()
def usage(r):
 v=r.get("usage");d=(v or {}).get("input_tokens_details") or {}
 if not isinstance(v,dict) or any(type(v.get(k)) is not int for k in ["input_tokens","output_tokens","total_tokens"]):raise RuntimeError("USAGE_MISSING")
 return {"input_tokens":v["input_tokens"],"cached_input_tokens":d.get("cached_tokens",0),"output_tokens":v["output_tokens"],"total_tokens":v["total_tokens"]}
def body(cfg,history,tools):return {"model":cfg["model"],"reasoning":{"effort":cfg["reasoning"]},"input":history,"tools":tools,"parallel_tool_calls":False,"store":False,"stream":False,"background":False,"truncation":"disabled","include":["reasoning.encrypted_content"],"max_output_tokens":cfg["limits"]["max_output_tokens"]}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);ap.add_argument("--credential-file",type=Path,required=True);ap.add_argument("--slot",required=True);ap.add_argument("--evidence",type=Path,required=True);a=ap.parse_args();cfg=json.loads((HERE/"EXECUTION-CONFIG.json").read_text());freeze=json.loads((HERE/"P3-05-EXECUTION-FREEZE.json").read_text());slots={x["id"]:x for x in freeze["schedule"]}
 if a.slot not in slots:raise RuntimeError("UNKNOWN_SLOT")
 if git("status","--porcelain") or git("rev-parse","HEAD")!=git("rev-parse","origin/"+cfg["branch"]):raise RuntimeError("RESEARCH_NOT_CLEAN_OR_PUSHED")
 runtime_paths={"runner_sha256":HERE/"run_slot.py","feedback_sha256":HERE/"feedback.py","budget_sha256":HERE.parent/"wf-02-common-workflow-repair"/"budget.py","action_drain_sha256":HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py"}
 for field,path in runtime_paths.items():
  if hashlib.sha256(path.read_bytes()).hexdigest()!=freeze[field]:raise RuntimeError("RUNTIME_BINDING_MISMATCH:"+field)
 for name,item in freeze["research_bindings"].items():
  if hashlib.sha256((RESEARCH/name).read_bytes()).hexdigest()!=item["sha256"]:raise RuntimeError("BINDING_MISMATCH:"+name)
 if hashlib.sha256((a.private_root/"PRIVATE-FREEZE.json").read_bytes()).hexdigest()!=freeze["private_freeze_sha256"]:raise RuntimeError("PRIVATE_MISMATCH")
 key=re.search(r"sk-[A-Za-z0-9_-]+",a.credential_file.read_text());
 if not key:raise RuntimeError("CREDENTIAL_NOT_FOUND")
 slot=slots[a.slot];task=a.private_root/slot["task"];ev=a.evidence;ev.mkdir(mode=0o700);host=F.FeedbackHost(slot["arm"],task/"baseline",ev/"workspace",task/"PUBLIC-VERIFIER.py",task/"HIDDEN-ACCEPTANCE.py",task/"REGRESSION.py");initial=host.revision;tools=host.host.tools();prompt=(HERE/"SYSTEM-PROMPT.txt").read_text();history=[{"role":"system","content":prompt},{"role":"user","content":(task/"PUBLIC-TASK.txt").read_text()+f"\nInitial source revision: {initial}\n"}]
 metrics={"generation_requests":0,"input_token_calls":0,"model_tool_calls":0,"tool_counts":{},"accepted_edits":0,"rejected_edits":0,"first_accepted_edit":None,"first_behavioral_feedback_request":None,"behavioral_feedback_seen_before_stop":False,"automatic_public_verifier_executions":0,"model_test_executions":0,"feedback_events":[],"actual_input_tokens":0,"actual_cached_input_tokens":0,"actual_output_tokens":0,"actual_total_tokens":0}
 save(ev/"identity.json",{**slot,"started_at":datetime.now(timezone.utc).isoformat(),"initial_revision":initial,"public_task_sha256":hashlib.sha256((task/"PUBLIC-TASK.txt").read_bytes()).hexdigest(),"tool_schema_sha256":hashlib.sha256(F.canonical(tools)).hexdigest()})
 counter=BUDGET.InputTokenCounter(cfg["input_token_counter"]["endpoint"],cfg["input_token_counter"]["estimate_bytes_per_token"],cfg["input_token_counter"]["timeout_seconds"]);seen=set();started=time.monotonic();stop=None;prior_failed=set()
 for ordinal in range(1,cfg["limits"]["max_generation_requests"]+1):
  if time.monotonic()-started>=cfg["limits"]["wall_seconds"]:stop="WALL_CAP";break
  request_body=body(cfg,history,tools);wire=BUDGET.canonical_bytes(request_body)
  if len(wire)>cfg["limits"]["max_request_bytes"]:stop="REQUEST_BYTES_CAP";break
  counted=counter.count(request_body,key.group());metrics["input_token_calls"]=counter.external_calls;save(ev/f"input-count-{ordinal:02d}.json",counted);ad=BUDGET.request_admission(len(wire),counted["input_tokens"],metrics["actual_total_tokens"],cfg["limits"]["max_output_tokens"],cfg["limits"]["max_request_bytes"],cfg["limits"]["total_provider_tokens"]);save(ev/f"admission-{ordinal:02d}.json",ad)
  if not ad["admitted"]:stop=ad["reasons"][0];break
  save(ev/f"request-{ordinal:02d}.json",request_body);before=metrics["actual_total_tokens"];metrics["generation_requests"]+=1;req=urllib.request.Request(cfg["responses_endpoint"],data=wire,headers={"Authorization":"Bearer "+key.group(),"Content-Type":"application/json"})
  try:
   with urllib.request.urlopen(req,timeout=min(cfg["limits"]["request_timeout_seconds"],cfg["limits"]["wall_seconds"]-(time.monotonic()-started))) as stream:raw=stream.read()
   (ev/f"response-{ordinal:02d}.json").write_bytes(raw);response=json.loads(raw);u=usage(response)
   for s,t in [("input_tokens","actual_input_tokens"),("cached_input_tokens","actual_cached_input_tokens"),("output_tokens","actual_output_tokens"),("total_tokens","actual_total_tokens")]:metrics[t]+=u[s]
   save(ev/f"response-accounting-{ordinal:02d}.json",{"usage":u,"request_utf8_bytes":len(wire),"response_sha256":hashlib.sha256(raw).hexdigest(),"response_id":response.get("id"),"model":response.get("model")})
  except Exception as exc:save(ev/f"provider-error-{ordinal:02d}.json",{"type":type(exc).__name__,"message":str(exc)});stop="PROVIDER_OR_USAGE_HOLD";break
  if not str(response.get("model","")).startswith(cfg["model"]):stop="MODEL_IDENTITY_HOLD";break
  if response.get("status")=="completed":history.extend(copy.deepcopy(response.get("output",[])))
  schemas={x["name"]:x["parameters"] for x in tools}
  def gate():
   if metrics["model_tool_calls"]>=cfg["limits"]["max_model_tool_calls"]:return "TOOL_CAP"
   if time.monotonic()-started>=cfg["limits"]["wall_seconds"]:return "WALL_CAP"
  def dispatch(name,args):
   nonlocal prior_failed
   metrics["model_tool_calls"]+=1;metrics["tool_counts"][name]=metrics["tool_counts"].get(name,0)+1;answer=host.dispatch(name,args);terminal=None
   if name=="test" and answer.get("ok"):metrics["model_test_executions"]+=1
   if name=="edit_exact":
    if answer.get("accepted_mutation"):
     metrics["accepted_edits"]+=1
     if metrics["first_accepted_edit"] is None:metrics["first_accepted_edit"]={"request_ordinal":ordinal,"actual_tokens_before_request":before,"actual_tokens_before_dispatch":metrics["actual_total_tokens"]}
     fb=answer.get("automatic_behavioral_feedback")
     if fb is not None:
      metrics["automatic_public_verifier_executions"]+=1;metrics["behavioral_feedback_seen_before_stop"]=True
      if metrics["first_behavioral_feedback_request"] is None:metrics["first_behavioral_feedback_request"]=ordinal
      if slot["arm"]=="B1":passed=sum(x["status"]=="PASS" for x in fb["events"]);total=len(fb["events"]);failed={x["probe_id"] for x in fb["events"] if x["status"]!="PASS"}
      else:passed=fb["passed_count"];total=fb["total_count"];failed=set(fb["failed_probe_ids"])
      rendered=F.canonical(fb);metrics["feedback_events"].append({"request_ordinal":ordinal,"revision":answer["revision"],"public_passed_count":passed,"public_total_count":total,"open_failed_probe_ids":sorted(failed),"closed_probes_since_prior":sorted(prior_failed-failed),"new_failures_since_prior":sorted(failed-prior_failed),"feedback_utf8_bytes":len(rendered),"feedback_token_accounting":{"kind":"CONSERVATIVE_ONE_BYTE_PER_TOKEN_UPPER_BOUND","tokens":len(rendered)},"generation_headroom":cfg["limits"]["max_generation_requests"]-ordinal});prior_failed=failed
    else:metrics["rejected_edits"]+=1
   if name=="finish" and answer.get("ok"):terminal="MODEL_FINISHED"
   return answer,terminal
  drained=DRAIN.drain_completed_response(response,dispatch,seen,schemas,gate)
  for idx,record in enumerate(drained["records"]):
   rendered=json.dumps(record["response"],ensure_ascii=False);save(ev/f"tool-{ordinal:02d}-{idx:02d}.json",{**record,"delivered_utf8_bytes":len(rendered.encode())});history.append({"type":"function_call_output","call_id":record["call"]["call_id"],"output":rendered})
  if drained["stop"]:stop=drained["stop"];break
  if not drained["records"]:stop="MODEL_STOP";break
 if stop is None:stop="MAX_GENERATION_REQUESTS"
 final_public=F.run_verifier(task/"PUBLIC-VERIFIER.py",host.visible_root);final=host.final_evaluate();summary={**slot,"initial_revision":initial,"final_revision":host.revision,"stop_reason":stop,"metrics":metrics,"final_public_verifier_status":final_public["status"],"final_hidden_task_correctness":final["hidden"]["status"],"regression_correctness":final["regression"]["status"],"public_pass_hidden_fail":final_public["status"]=="PASS" and final["hidden"]["status"]=="FAIL","host_or_adapter_defect":stop in {"PROVIDER_OR_USAGE_HOLD","MODEL_IDENTITY_HOLD","HOST_ADAPTER_EXCEPTION_HOLD"},"automatic_retries":0,"replacement_runs":0,"extra_runs":0}
 save(ev/"final-public.json",final_public);save(ev/"final-host-only.json",final);save(ev/"summary.json",summary);print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
