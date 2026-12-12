"""Freeze the independent exact replication from canonical Git blobs."""
import hashlib, json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BOUND = [
 "studies/cl-pilot-01-raw-source/CONFIG.json", "studies/cl-pilot-01-raw-source/QUALIFICATION.json",
 "studies/cl-pilot-01-raw-source/CROSS-LAYER-VALIDATION.json", "studies/cl-pilot-01-raw-source/SLICE-AUDIT.json",
 "studies/cl-pilot-01-raw-source/SYSTEM-PROMPT.txt", "studies/cl-pilot-01-raw-source/TASK-W02-1.md",
 "studies/cl-pilot-01-raw-source/TASK-W02-2.md", "studies/cl-pilot-01-raw-source/TASK-W02-3.md",
 "studies/cl-pilot-01-raw-source/prepare.py", "studies/cl-pilot-01-raw-source/unified_workbench.py",
 "studies/cl-pilot-01-host-repair-01/host_repair.py", "studies/wf-02-common-workflow-repair/budget.py",
 "studies/wf-02-tool-result-delivery-repair/workflow.py", "studies/cl-mech-02-immediate-post-edit-check/post_edit_check.py",
 "studies/cl-mech-02-immediate-post-edit-check/run_slot.py", "studies/cl-mech-03-compact-actionable-projection/PROJECT-OUTLINE.txt",
 "studies/cl-mech-03-compact-actionable-projection/PROJECTION.json", "studies/cl-mech-03-compact-actionable-projection/EXECUTION-FREEZE.json",
 "studies/cl-rep-01-compact-projection-replication/CONFIG.json", "studies/cl-rep-01-compact-projection-replication/ZERO-MODEL-VALIDATION.json",
 "studies/cl-rep-01-compact-projection-replication/post_edit_check.py", "studies/cl-rep-01-compact-projection-replication/run_slot.py"]

def git(*args): return subprocess.check_output(["git", "-C", str(ROOT), *args])
def main():
 if git("status", "--porcelain").decode(): raise SystemExit("WORKTREE_NOT_CLEAN")
 head=git("rev-parse","HEAD").decode().strip(); config=json.loads(git("show","HEAD:studies/cl-rep-01-compact-projection-replication/CONFIG.json")); validation=json.loads(git("show","HEAD:studies/cl-rep-01-compact-projection-replication/ZERO-MODEL-VALIDATION.json"))
 if config["status"]!="QUALIFIED_READY_FOR_EXECUTION_FREEZE" or validation["status"]!="PASS": raise SystemExit("ZERO_MODEL_GATE_NOT_PASS")
 bindings={}
 for path in BOUND:
  data=git("show",f"HEAD:{path}"); bindings[path]={"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)}
 value={"schema":"alva.cl-rep-01.execution-freeze.v1","status":"FROZEN_READY_FOR_TWELVE_RUN_EXECUTION","freeze_commit":head,
  "research_start_commit":config["research_start_commit"],"core_commit":config["core_commit"],"application_commit":config["application_commit"],"binary_sha256":config["binary_sha256"],
  "projection":config["projection"],"model":config["model"],"reasoning":config["reasoning"],"limits":config["limits"],"tool_surface":config["tool_surface"],"execution_order":config["execution_order"],"bindings":bindings,
  "primary_rule":"For each task and repetition, C1 is paired-earlier only if its first accepted edit ordinal and pre-edit actual provider tokens are both lower than C0; missing edit is infinity.",
  "classification_rules":{"COMPACT_PROJECTION_SIGNAL_REPLICATED":"paired-earlier in at least 4 of 6 comparisons and in at least 2 task families","COMPACT_PROJECTION_PARTIALLY_REPLICATED":"paired-earlier in 2 or 3 comparisons","COMPACT_PROJECTION_NOT_REPLICATED":"paired-earlier in 0 or 1 comparisons","TASK_HETEROGENEITY_REPLICATED":"W02-1 and W02-3 each paired-earlier at least once while W02-2 is paired-earlier zero times"},
  "descriptive_only":True,"significance_test_required":False,"discovery_runs_in_primary_counts":0,"model_generation_calls_before_freeze":0,"input_token_counter_calls_before_freeze":0}
 (HERE/"EXECUTION-FREEZE.json").write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8",newline="\n")
if __name__=="__main__": main()
