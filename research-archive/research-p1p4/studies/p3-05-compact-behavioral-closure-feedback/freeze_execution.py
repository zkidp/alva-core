"""Validate and freeze P3-05 before any generation request."""
import argparse,hashlib,importlib.util,json,platform,subprocess,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1];CORE=Path(r"%USERPROFILE%\Desktop\alva-repos\_tmp\wf02-common-core")
START="cdf6b22a88cc4f493d849eaf6fd3fa867de3d5c9";PRIVATE_SHA="2f42ed50fd6e615f4ae89fbf4ea38e26282c667c06222c6106caf67152ef26ad"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def git(root,*args):return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()
def load(path):
 s=importlib.util.spec_from_file_location("p305_feedback",path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 a=argparse.ArgumentParser();a.add_argument("--private-root",type=Path,required=True);args=a.parse_args()
 design=json.loads((HERE/"FRESH-TASK-DESIGN.json").read_text());private=json.loads((args.private_root/"PRIVATE-FREEZE.json").read_text());pilot=json.loads((HERE/"PILOT-DESIGN.json").read_text());sep=json.loads((HERE/"PUBLIC-HIDDEN-SEPARATION.json").read_text());prov=json.loads((HERE/"COMPACT-PROVENANCE-SPEC.json").read_text());feas=json.loads((HERE/"FEASIBILITY-RESULT.json").read_text());cfg=json.loads((HERE/"EXECUTION-CONFIG.json").read_text());F=load(HERE/"feedback.py")
 task_checks=[]
 for public in design["tasks"]:
  private_row=next(x for x in private["tasks"] if x["id"]==public["id"]);root=args.private_root/public["id"]
  actual={"public_task_sha256":sha(root/"PUBLIC-TASK.txt"),"initial_tree_sha256":F.load_common_host().source_revision(root/"baseline"),"public_verifier_sha256":sha(root/"PUBLIC-VERIFIER.py"),"hidden_acceptance_sha256":sha(root/"HIDDEN-ACCEPTANCE.py"),"reference_tree_sha256":F.load_common_host().source_revision(root/"reference"),"regression_sha256":sha(root/"REGRESSION.py")}
  mutants=[{"name":m["name"],"tree_sha256":F.load_common_host().source_revision(root/"mutants"/m["name"])} for m in public["partial_mutants"]]
  task_checks.append({"id":public["id"],"bindings_match":all(public[k]==v==private_row[k] for k,v in actual.items()),"mutants_match":mutants==[{"name":m["name"],"tree_sha256":m["tree_sha256"]} for m in public["partial_mutants"]]})
 schedule=[{"ordinal":x["ordinal"],"id":f"{x['task']}-{x['arm']}","task":x["task"],"arm":x["arm"]} for x in pilot["schedule"]]
 tools=F.load_common_host().canonical(F.load_common_host().TOOLS)
 names=["feedback.py","build_and_validate.py","SYSTEM-PROMPT.txt","EXECUTION-CONFIG.json","PILOT-DESIGN.json","FRESH-TASK-DESIGN.json","PUBLIC-HIDDEN-SEPARATION.json","COMPACT-PROVENANCE-SPEC.json","FEASIBILITY-RESULT.json"]
 bindings={str((HERE/name).relative_to(RESEARCH)).replace("\\","/"):{"sha256":sha(HERE/name),"bytes":(HERE/name).stat().st_size} for name in names}
 head=git(RESEARCH,"rev-parse","HEAD");ancestor=subprocess.run(["git","-C",str(RESEARCH),"merge-base","--is-ancestor",START,head]).returncode==0
 checks={"research_start_exact_ancestor":ancestor,"origin_equals_head":git(RESEARCH,"rev-parse","origin/"+cfg["branch"])==head,"research_clean_before_freeze":not git(RESEARCH,"status","--porcelain"),"core_exact":git(CORE,"rev-parse","HEAD")=="2155aee86bc93b824d9ac6c57c51c2f72e519e25","core_clean":not git(CORE,"status","--porcelain"),"private_freeze_exact":sha(args.private_root/"PRIVATE-FREEZE.json")==PRIVATE_SHA,"six_bindings_exact":len(task_checks)==6 and all(x["bindings_match"] and x["mutants_match"] for x in task_checks),"public_hidden_separation_pass":sep["status"]=="PASS","compact_provenance_pass":prov["status"]=="PASS" and prov["validator_disposition"]=="NO_ADDITIONAL_TASK_FACTS_BEYOND_PUBLIC_VERIFIER","feasibility_pass":feas["status"]=="PASS","b1_b2_trigger_identical":feas["checks"]["b1_b2_timing_identical"],"b1_raw_exact":feas["checks"]["b1_raw_exact"],"b2_deterministic":feas["checks"]["b2_deterministic_derivation"],"hidden_final_only":sep["rules"]["hidden_acceptance_final_only"] and sep["rules"]["model_facing_test_returns_public_only"],"schedule_18_exact":len(schedule)==18 and [x["ordinal"] for x in schedule]==list(range(1,19)),"pilot_not_started":pilot["model_execution"]=="NOT_STARTED"}
 out={"schema":"alva.p3-05.execution-freeze.v1","status":"PASS" if all(checks.values()) else "HOLD_P3_05_EXECUTION_FREEZE","research_start":START,"core_commit":"2155aee86bc93b824d9ac6c57c51c2f72e519e25","private_freeze_sha256":PRIVATE_SHA,"checks":checks,"task_bindings":task_checks,"research_bindings":bindings,"runner_sha256":sha(HERE/"run_slot.py"),"feedback_sha256":sha(HERE/"feedback.py"),"budget_sha256":sha(HERE.parent/"wf-02-common-workflow-repair"/"budget.py"),"system_prompt_sha256":sha(HERE/"SYSTEM-PROMPT.txt"),"tool_schema_sha256":hashlib.sha256(tools).hexdigest(),"python_runtime":{"implementation":platform.python_implementation(),"version":platform.python_version()},"model":cfg["model"],"reasoning":cfg["reasoning"],"limits":cfg["limits"],"action_drain_sha256":sha(HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py"),"response_delivery":"COMPLETED_ONLY_ORDERED_ACTION_DRAIN_WITH_COMMON_GATES","schedule":schedule,"fresh_checkout_session":True,"trajectory_transfer":False,"model_generation_calls_before_freeze":0}
 (HERE/"P3-05-EXECUTION-FREEZE.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n");print(json.dumps({"status":out["status"],"checks":checks},indent=2))
 if out["status"]!="PASS":raise SystemExit(1)
if __name__=="__main__":main()
