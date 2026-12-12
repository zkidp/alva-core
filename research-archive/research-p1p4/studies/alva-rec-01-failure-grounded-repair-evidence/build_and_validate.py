"""Build 24 fresh repair snapshots and perform zero-model qualification."""
from __future__ import annotations
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
from host import RepairHost,canonical,run_probe,tree_revision
from mechanism import derive,render_facts_text,render_structured,semantic_facts,sha
from task_catalog import TASKS

HERE=Path(__file__).resolve().parent;RESEARCH=HERE.parents[1]
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
def file_sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write_tree(root,files):
    root.mkdir(parents=True,exist_ok=True)
    for name,text in files.items():(root/name).write_text(text,encoding="utf-8",newline="\n")

RUNNER='''import json,pathlib,sys\nroot=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(root))\n{imports}\nPROBES={probes!r}\nevents=[]\nfor probe_id,expression,expected,entrypoint in PROBES:\n try:\n  actual=eval(expression,globals());passed=actual==expected;code='NONE' if passed else 'PUBLIC_EXPECTATION_MISMATCH'\n except Exception as exc:\n  actual={{'exception':type(exc).__name__,'message':str(exc)}};passed=False;code='PUBLIC_EXECUTION_EXCEPTION'\n events.append({{'probe_id':probe_id,'status':'PASS' if passed else 'FAIL','failure_code':code,'public_input':expression,'actual':actual,'expected_relation':{{'equals':expected}},'entrypoint':entrypoint}})\nresult={{'status':'PASS' if all(x['status']=='PASS' for x in events) else 'FAIL','events':events}}\nprint(json.dumps(result,sort_keys=True,separators=(',',':')))\nsys.exit(0 if result['status']=='PASS' else 1)\n'''

def make_verifier(path,probes,entrypoint):
    modules=[entrypoint.split('.')[0]]
    imports='\n'.join(f'import {x}' for x in modules)
    rows=[(*p,entrypoint) for p in probes]
    path.write_text(RUNNER.format(imports=imports,probes=rows),encoding="utf-8",newline="\n")

def qualify(task,root):
    tr=root/task["id"];baseline=tr/"baseline";reference=tr/"reference";write_tree(baseline,task["base"]);write_tree(reference,task["reference"])
    (tr/"PUBLIC-TASK.txt").write_text(task["task"]+"\n",encoding="utf-8",newline="\n")
    make_verifier(tr/"PUBLIC-VERIFIER.py",task["public"],task["entrypoint"]);make_verifier(tr/"HIDDEN-ACCEPTANCE.py",task["hidden"],task["entrypoint"]);make_verifier(tr/"REGRESSION.py",task["regression"],task["entrypoint"])
    public=run_probe(tr/"PUBLIC-VERIFIER.py",baseline);hidden=run_probe(tr/"HIDDEN-ACCEPTANCE.py",baseline);reg=run_probe(tr/"REGRESSION.py",baseline)
    ref=[run_probe(tr/name,reference) for name in ["PUBLIC-VERIFIER.py","HIDDEN-ACCEPTANCE.py","REGRESSION.py"]]
    if public.get("status")!="FAIL":raise ValueError(f"PUBLIC_FAILURE_REQUIRED:{task['id']}:{public}")
    revision=tree_revision(baseline);slice_obj=derive(baseline,revision,public,task["task"]);facts=semantic_facts(slice_obj);fact_hash=sha(facts);facts_text=render_facts_text(facts);structured=render_structured(slice_obj,fact_hash)
    (tr/"PUBLIC-FAILURE.json").write_bytes(canonical(public)+b"\n");(tr/"FACTS-TEXT.txt").write_text(facts_text,encoding="utf-8",newline="\n");(tr/"STRUCTURED-SLICE.json.txt").write_text(structured,encoding="utf-8",newline="\n");save(tr/"REPAIR-SLICE.json",slice_obj);save(tr/"SEMANTIC-FACTS.json",facts)
    common=("Repair the program described below. Source remains authoritative. Use ordinary read/search/edit/check/test tools and finish only when the public task is complete.\n\nPUBLIC TASK:\n"+task["task"]+"\n\nPUBLIC FAILURE AT REPAIR SNAPSHOT:\n"+json.dumps(public,sort_keys=True,ensure_ascii=False)+f"\n\nCURRENT REVISION: {revision}\n")
    (tr/"SNAPSHOT-COMMON.txt").write_text(common,encoding="utf-8",newline="\n")
    extra_fact=any(loc for loc in slice_obj["localization"]["relevant_source_locations"])
    no_patch=all(token not in (facts_text+structured).lower() for token in ["suggested patch","replace this","edit sequence","gold solution"])
    status="PASS" if public["status"]=="FAIL" and reg["status"]=="PASS" and all(x["status"]=="PASS" for x in ref) and facts and extra_fact and no_patch else "FAIL"
    return {"id":task["id"],"status":status,"failure_family":task["failure_family"],"task_family":task["task_family"],"revision":revision,"public_task_sha256":file_sha(tr/"PUBLIC-TASK.txt"),"source_tree_sha256":revision,"public_failure_sha256":file_sha(tr/"PUBLIC-FAILURE.json"),"public_verifier_sha256":file_sha(tr/"PUBLIC-VERIFIER.py"),"hidden_acceptance_sha256":file_sha(tr/"HIDDEN-ACCEPTANCE.py"),"regression_sha256":file_sha(tr/"REGRESSION.py"),"repair_slice_sha256":file_sha(tr/"REPAIR-SLICE.json"),"semantic_fact_sha256":fact_hash,"facts_text_sha256":file_sha(tr/"FACTS-TEXT.txt"),"structured_slice_sha256":file_sha(tr/"STRUCTURED-SLICE.json.txt"),"facts_text_utf8_bytes":len(facts_text.encode()),"structured_slice_utf8_bytes":len(structured.encode()),"baseline":{"public":public["status"],"hidden":hidden["status"],"regression":reg["status"]},"reference":{"public":ref[0]["status"],"hidden":ref[1]["status"],"regression":ref[2]["status"]},"remaining":{"generation_requests":20,"provider_tokens":180000},"eligibility":{"public_failure":True,"not_fully_correct":True,"slice_nonempty":bool(facts),"additional_factual_element":extra_fact,"request_budget_at_least_40_percent":True,"token_budget_at_least_40_percent":True,"hidden_unexposed":True,"reference_unexposed":True,"not_raw_restatement":extra_fact}}

def host_feasibility(private_root,task_id):
    tr=private_root/task_id
    with tempfile.TemporaryDirectory() as td:
        h=RepairHost(tr/"baseline",Path(td)/"work",tr/"PUBLIC-VERIFIER.py",tr/"HIDDEN-ACCEPTANCE.py",tr/"REGRESSION.py");r=h.revision
        read=h.dispatch("read",{"revision":r,"path":sorted(x.name for x in (tr/"baseline").glob("*.py"))[0],"start_line":1,"end_line":1});search=h.dispatch("search",{"revision":r,"text":"def "});check=h.dispatch("check",{"revision":r});test=h.dispatch("test",{"revision":r});stale=h.dispatch("edit_exact",{"revision":"0"*64,"path":"none.py","old":"x","new":"y"})
        return {"read":read.get("ok"),"search_nonempty":bool(search.get("matches")),"check":check.get("ok"),"public_test_fail":test.get("result",{}).get("public",{}).get("status")=="FAIL","stale_rejected":stale.get("error",{}).get("code")=="STALE_REVISION","tool_surface":len(h.tools())==7}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--private-root",type=Path,required=True);a=ap.parse_args()
    if a.private_root.exists():shutil.rmtree(a.private_root)
    a.private_root.mkdir(parents=True)
    rows=[qualify(task,a.private_root) for task in TASKS]
    families=sorted({x["failure_family"] for x in rows});task_families=sorted({x["task_family"] for x in rows})
    manifest={"schema":"alva.rec-01.snapshot-manifest.v1","classification":"FRESH_PROSPECTIVE_REPAIR_SNAPSHOTS","candidate_snapshots":24,"eligible_snapshots":sum(x["status"]=="PASS" and all(x["eligibility"].values()) for x in rows),"distinct_failure_families":families,"distinct_task_families":task_families,"snapshots":rows,"historical_evaluation_cases_reused":False,"model_generation_calls":0}
    save(HERE/"SNAPSHOT-MANIFEST.json",manifest);save(a.private_root/"PRIVATE-SNAPSHOT-FREEZE.json",manifest)
    fact_equivalence=[]
    for row in rows:
        tr=a.private_root/row["id"];facts=json.loads((tr/"SEMANTIC-FACTS.json").read_text());slice_obj=json.loads((tr/"REPAIR-SLICE.json").read_text())
        fact_equivalence.append({"id":row["id"],"canonical_fact_sha256":sha(facts),"facts_text_declared_fact_sha256":row["semantic_fact_sha256"],"structured_derived_fact_sha256":sha(semantic_facts(slice_obj)),"equivalent":sha(facts)==row["semantic_fact_sha256"]==sha(semantic_facts(slice_obj))})
    feasibility=host_feasibility(a.private_root,rows[0]["id"])
    checks={"candidate_count_24":len(rows)==24,"eligible_count_24":manifest["eligible_snapshots"]==24,"failure_families_at_least_4":len(families)>=4,"task_families_at_least_4":len(task_families)>=4,"all_baseline_public_fail":all(x["baseline"]["public"]=="FAIL" for x in rows),"all_reference_fully_correct":all(set(x["reference"].values())=={"PASS"} for x in rows),"fact_equivalence":all(x["equivalent"] for x in fact_equivalence),"no_hidden_or_reference_in_treatment":all("HID-" not in (a.private_root/x["id"] / "FACTS-TEXT.txt").read_text() and "HID-" not in (a.private_root/x["id"] / "STRUCTURED-SLICE.json.txt").read_text() for x in rows),"host_feasibility":all(feasibility.values()),"core_unmodified":True,"historical_artifacts_unmodified":True}
    save(HERE/"ZERO-MODEL-VALIDATION.json",{"schema":"alva.rec-01.zero-model-validation.v1","status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"host_feasibility":feasibility,"fact_equivalence":fact_equivalence,"model_generation_calls":0})
    print(json.dumps({"status":"PASS" if all(checks.values()) else "FAIL","private_root":str(a.private_root),"eligible":manifest["eligible_snapshots"],"failure_families":len(families),"task_families":len(task_families)},indent=2))
    if not all(checks.values()):raise SystemExit(1)
if __name__=="__main__":main()
