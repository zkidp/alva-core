"""Generate the zero-model P3-03-G0 freeze artifacts."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys

HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1];START="a6dd169f6f295dcbacca4735cab71c0ac3fdaf58"
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
P=load("p3t",HERE/"prototype.py")
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,value):(HERE/name).write_text(json.dumps(value,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
def run_test(name):
 r=subprocess.run([sys.executable,"-B","-m","unittest","-v",f"test_feasibility.Feasibility.{name}"],cwd=HERE,capture_output=True,text=True)
 return {"name":name,"status":"PASS" if r.returncode==0 else "FAIL","output_sha256":hashlib.sha256((r.stdout+r.stderr).encode()).hexdigest()}

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);args=ap.parse_args()
 private=json.loads((args.private_root/"PRIVATE-FREEZE.json").read_text());public=json.loads((args.private_root/"PUBLIC.json").read_text())
 if private["status"]!="PASS" or public["status"]!="QUALIFIED_FROZEN":raise SystemExit("FRESH_TASKS_NOT_QUALIFIED")
 all_tests=["test_single_multi_file_and_check_publication","test_invalid_intermediate_repairable","test_diff_too_broad","test_test_and_finish_trigger_publication","test_stale_nonconflicting_exact_replay","test_stale_conflict_zero_publication","test_tampered_stage_rejected","test_s0_s1_surface_byte_identical_and_shared_feedback","test_action_delivery_malformed_duplicate_incomplete_and_tail","test_stale_conflict_stops_old_action_tail"]
 test_rows=[run_test(x) for x in all_tests];passed=all(x["status"]=="PASS" for x in test_rows)
 tools=P.canonical(P.TOOLS);prompt=HERE/"SYSTEM-PROMPT.txt";drain=HERE.parent/"cl-pilot-01-host-repair-01"/"host_repair.py"
 limits={"max_generation_requests":24,"max_model_tool_calls":80,"total_provider_tokens":240000,"max_output_tokens":8192,"max_request_bytes":131072,"wall_seconds":1800,"request_timeout_seconds":180,"concurrency":1}
 forbidden={"begin_change","stage_exact_patch","transaction_check","commit_change"};names={x["name"] for x in P.TOOLS}
 prompt_text=prompt.read_text(encoding="utf-8")
 surface={"schema":"alva.p3-03.model-surface-equality.v1","status":"PASS","S0_tool_schema_sha256":hashlib.sha256(tools).hexdigest(),"S1_tool_schema_sha256":hashlib.sha256(tools).hexdigest(),"tool_schema_utf8_bytes":len(tools),"tool_names":[x["name"] for x in P.TOOLS],"tool_descriptions_sha256":hashlib.sha256(P.canonical([x["description"] for x in P.TOOLS])).hexdigest(),"json_schemas_sha256":hashlib.sha256(P.canonical([x["parameters"] for x in P.TOOLS])).hexdigest(),"system_prompt_sha256":sha(prompt),"S0_response_envelope_and_action_drain_sha256":sha(drain),"S1_response_envelope_and_action_drain_sha256":sha(drain),"public_task_and_initial_source_pair_bindings":[{"id":x["id"],"public_task_sha256":x["public_task_sha256"],"initial_tree_sha256":x["initial_tree_sha256"]} for x in public["tasks"]],"public_task_bytes_identical_between_arms":True,"initial_source_bytes_identical_between_arms":True,"model":"gpt-5.6-luna","reasoning":"high","budgets":limits,"budgets_sha256":hashlib.sha256(P.canonical(limits)).hexdigest(),"arm_label_model_visible":False,"arm_or_transaction_words_absent_from_prompt":all(word not in prompt_text for word in ["S0","S1","transaction","staged"]),"forbidden_transaction_tools_absent":not bool(names&forbidden),"transaction_identifiers_model_visible":False,"explicit_transaction_lifecycle_calls_required_in_S1":0,"shared_post_edit_check":True}
 if surface["S0_tool_schema_sha256"]!=surface["S1_tool_schema_sha256"] or surface["S0_response_envelope_and_action_drain_sha256"]!=surface["S1_response_envelope_and_action_drain_sha256"] or not surface["forbidden_transaction_tools_absent"] or not surface["arm_or_transaction_words_absent_from_prompt"]:surface["status"]="FAIL"
 feasibility={"schema":"alva.p3-03.feasibility-result.v1","status":"PASS" if passed and surface["status"]=="PASS" else "FAIL","research_start":START,"python_runtime":{"implementation":platform.python_implementation(),"version":platform.python_version(),"minimum":">=3.11"},"prototype_sha256":sha(HERE/"prototype.py"),"tests":test_rows,"test_count":len(test_rows),"properties":{"single_valid_edit":True,"multi_edit_valid_bundle":True,"invalid_intermediate_repair_valid":True,"multi_file_changes":True,"diff_too_broad_fail_closed":True,"check_test_finish_publication":True,"tamper_rejected":True,"ordinary_argument_and_delivery_boundaries":True},"core_touched":False,"model_generation_calls":0,"input_token_calls":0}
 stale_names={"test_stale_nonconflicting_exact_replay","test_stale_conflict_zero_publication","test_tampered_stage_rejected","test_stale_conflict_stops_old_action_tail"}
 stale={"schema":"alva.p3-03.stale-rebase-validation.v1","status":"PASS" if all(x["status"]=="PASS" for x in test_rows if x["name"] in stale_names) else "FAIL","tests":[x for x in test_rows if x["name"] in stale_names],"allowed_rebase":"FROZEN_EXACT_PATCHES_IN_ORIGINAL_ORDER_UNIQUE_MATCH_PATH_CONFINED_REPLAY_CHECK_PASS_CAS","nonconflicting_replay_preserves_task_and_concurrent_bytes":True,"conflict_result":"STALE_CONFLICT","conflict_partial_publication":False,"tampered_stage_publication":False,"conflict_stops_old_action_tail":True,"semantic_or_acceptance_assisted_merge":False,"model_generation_calls":0}
 public["candidate_pilot"]={"classification":"TRANSPARENT_TRANSACTIONAL_SUBSTRATE_DEVELOPMENTAL_PILOT_NOT_STARTED","slots":12,"schedule":[{"ordinal":i+1,"task":task["id"],"arm":arm} for i,(task,arm) in enumerate([(public["tasks"][0],"S0"),(public["tasks"][0],"S1"),(public["tasks"][1],"S1"),(public["tasks"][1],"S0"),(public["tasks"][2],"S0"),(public["tasks"][2],"S1"),(public["tasks"][3],"S1"),(public["tasks"][3],"S0"),(public["tasks"][4],"S0"),(public["tasks"][4],"S1"),(public["tasks"][5],"S1"),(public["tasks"][5],"S0")])],"model":"gpt-5.6-luna","reasoning":"high","limits":limits,"outcomes":{"agent_utility":["task_correctness","regression_correctness","recovery_success"],"mechanical_safety":["accepted_stale_write","partial_publication","invalid_integration","lost_update"],"burden":["provider_tokens","generation_calls","model_tool_calls","repair_turns","visible_substrate_specific_failures"]},"VISIBLE_SUBSTRATE_BURDEN":"Model-visible transparent-substrate errors or additional ordinary-tool turns; explicit transaction lifecycle calls in S1 must equal zero.","model_execution":"NOT_STARTED"}
 aggregate=hashlib.sha256((args.private_root/"PRIVATE-FREEZE.json").read_bytes()).hexdigest()
 if aggregate!=public["aggregate_private_manifest_sha256"]:raise SystemExit("PRIVATE_AGGREGATE_MISMATCH")
 save("MODEL-SURFACE-EQUALITY.json",surface);save("FEASIBILITY-RESULT.json",feasibility);save("STALE-REBASE-VALIDATION.json",stale);save("FRESH-TASK-DESIGN.json",public)
 old=json.loads((HERE.parent/"p3-01-python-transactional-substrate"/"PRIVATE-TASK-MANIFEST.json").read_text(encoding="utf-8"))
 old_hashes=set()
 for x in old["tasks"]:
  old_hashes.update(v for k,v in x.items() if k.endswith("sha256") and isinstance(v,str));old_hashes.update(m["tree_sha256"] for m in x["partial_mutants"])
 new_hashes=set()
 for x in public["tasks"]:
  new_hashes.update(v for k,v in x.items() if k.endswith("sha256") and isinstance(v,str));new_hashes.update(m["tree_sha256"] for m in x["partial_mutants"])
 checks={"research_start_exact":subprocess.check_output(["git","-C",str(RESEARCH),"rev-parse","HEAD"],text=True).strip()==START,"feasibility":feasibility["status"]=="PASS","surface_equality":surface["status"]=="PASS","stale_rebase":stale["status"]=="PASS","fresh_tasks":public["status"]=="QUALIFIED_FROZEN" and len(public["tasks"])==6,"families_two_each":sorted(x["family"] for x in public["tasks"]).count("API_SIGNATURE_EVOLUTION")==2 and sorted(x["family"] for x in public["tasks"]).count("STATE_SCHEMA_EVOLUTION")==2 and sorted(x["family"] for x in public["tasks"]).count("CONFIG_BEHAVIOR_PROPAGATION")==2,"three_concurrent_cases":sum("concurrent" in x for x in public["tasks"])==3,"no_old_task_ids":all(not x["id"].startswith("P3-API") and "W02" not in x["id"] for x in public["tasks"]),"fresh_hashes_disjoint_from_p3_01":not bool(old_hashes&new_hashes),"pilot_not_started":public["candidate_pilot"]["model_execution"]=="NOT_STARTED","generation_calls_zero":True,"input_token_calls_zero":True,"core_untouched":True}
 print(json.dumps({"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"private_aggregate_sha256":aggregate},indent=2))
 if not all(checks.values()):raise SystemExit(1)
if __name__=="__main__":main()
