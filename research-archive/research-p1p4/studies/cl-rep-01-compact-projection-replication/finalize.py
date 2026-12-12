"""Offline CL-REP-01 finalization; no provider calls."""
import argparse, importlib.util, json, shutil, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
BASE=mod("clrep01_base",HERE.parent/"cl-mech-02-immediate-post-edit-check"/"finalize.py")
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p,v): BASE.save(p,v)
def first_valid(trace): return next((e["edit_ordinal"] for e in trace["accepted_edit_trace"] if e["automatic_check"] and e["automatic_check"]["status"]=="PASS"),None)

def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--evidence-parent",required=True); ap.add_argument("--archive-parent",required=True); a=ap.parse_args()
 ep,apath=Path(a.evidence_parent).resolve(),Path(a.archive_parent).resolve(); config=load(HERE/"CONFIG.json"); out=HERE/"results"
 if out.exists() and any(p.is_file() for p in out.rglob("*")): raise RuntimeError("RESULTS_ALREADY_EXIST")
 rows=[]; traces={}; archives=[]
 for slot in config["execution_order"]:
  ev=ep/f"{slot['id']}-EVIDENCE"; summary=ev/"summary.json"; row=load(summary)
  if row["id"]!=slot["id"] or row["host_or_adapter_defect"]: raise RuntimeError("UNINTERPRETABLE_SLOT:"+slot["id"])
  rows.append(row); traces[row["id"]]=BASE.trace_slot(ev,row); dest=out/row["id"]; dest.mkdir(parents=True,exist_ok=True); shutil.copyfile(summary,dest/"RESULT.json")
  archive=apath/f"{row['id']}-EXECUTION.zip"
  if archive.exists(): raise RuntimeError("ARCHIVE_ALREADY_EXISTS:"+str(archive))
  files=sorted(p for p in ev.rglob("*") if p.is_file())
  with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for p in files:
    info=zipfile.ZipInfo((Path("evidence")/p.relative_to(ev)).as_posix(),(1980,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED
    with p.open("rb") as src,z.open(info,"w") as dst: shutil.copyfileobj(src,dst)
  man={"schema":"alva.cl-rep-01.raw-archive-manifest.v1","slot":row["id"],"archive_file":archive.name,"local_path":archive.as_posix(),"sha256":BASE.sha(archive),"bytes":archive.stat().st_size,"entries":len(files),"summary_sha256":BASE.sha(summary)}
  save(dest/"RAW-ARCHIVE-MANIFEST.json",man); archives.append(man)
 by={(r["repetition"],r["task"],r["condition"]):r for r in rows}; pairs=[]
 for rep in (1,2):
  for task in ("W02-1","W02-2","W02-3"):
   c0,c1=by[(rep,task,"C0")],by[(rep,task,"C1")]; f0,f1=c0["first_accepted_edit"],c1["first_accepted_edit"]
   earlier=bool(f1) and (not f0 or (f1["request_ordinal"]<f0["request_ordinal"] and f1["actual_tokens_before_request"]<f0["actual_tokens_before_request"]))
   pairs.append({"repetition":rep,"task":task,"paired_earlier_action":earlier,
    "C0":{"slot":c0["id"],"first_edit_ordinal":f0["request_ordinal"] if f0 else None,"pre_edit_actual_provider_tokens":f0["actual_tokens_before_request"] if f0 else None,"pre_edit_unique_source_bytes":f0["pre_edit_unique_source_bytes"] if f0 else None,"pre_edit_relevant_slice_coverage":f0["pre_edit_relevant_slice_coverage"] if f0 else None},
    "C1":{"slot":c1["id"],"first_edit_ordinal":f1["request_ordinal"] if f1 else None,"pre_edit_actual_provider_tokens":f1["actual_tokens_before_request"] if f1 else None,"pre_edit_unique_source_bytes":f1["pre_edit_unique_source_bytes"] if f1 else None,"pre_edit_relevant_slice_coverage":f1["pre_edit_relevant_slice_coverage"] if f1 else None}})
 counts={task:sum(p["paired_earlier_action"] for p in pairs if p["task"]==task) for task in ("W02-1","W02-2","W02-3")}; total=sum(counts.values())
 primary="COMPACT_PROJECTION_SIGNAL_REPLICATED" if total>=4 and sum(v>0 for v in counts.values())>=2 else "COMPACT_PROJECTION_PARTIALLY_REPLICATED" if total in (2,3) else "COMPACT_PROJECTION_NOT_REPLICATED"
 modifiers=[]
 if counts["W02-1"]>0 and counts["W02-3"]>0 and counts["W02-2"]==0: modifiers.append("TASK_HETEROGENEITY_REPLICATED")
 closure=[]; headroom=[]
 for row in rows:
  t=traces[row["id"]]; f=row["first_accepted_edit"]; fv=first_valid(t)
  closure.append({"slot":row["id"],"repetition":row["repetition"],"task":row["task"],"condition":row["condition"],"reaches_check_valid_revision_after_edit":fv is not None,"first_check_valid_edit_ordinal":fv,"final_check_valid":row["final_check"]=="PASS"})
  headroom.append({"slot":row["id"],"repetition":row["repetition"],"task":row["task"],"condition":row["condition"],"requests_remaining_after_first_edit":24-f["request_ordinal"] if f else None,"token_headroom_after_first_edit_dispatch":240000-f["actual_tokens_before_dispatch"] if f else None,"post_edit_model_turns":row["metrics"]["generation_requests"]-f["request_ordinal"] if f else 0,"subsequent_accepted_repair_edits":max(0,row["metrics"]["accepted_edits"]-1),"task_correctness":row["final_task_correctness"],"B1_B11":row["B1_B11"],"C1_C11":row["C1_C11"],"total_tokens":row["metrics"]["actual_total_tokens"]})
 projruns=[{"slot":r["id"],"generation_requests":r["metrics"]["generation_requests"],"outline_repeated_utf8_bytes":6462*r["metrics"]["generation_requests"],"outline_repeated_provider_token_footprint":1845*r["metrics"]["generation_requests"],"cached_input_not_deducted":True} for r in rows if r["condition"]=="C1"]
 projection={"schema":"alva.cl-rep-01.projection-accounting.v1","outline_sha256":config["projection"]["sha256"],"outline_utf8_bytes":6462,"outline_provider_tokens":1845,"runs":projruns,"totals":{"repeated_utf8_bytes":sum(r["outline_repeated_utf8_bytes"] for r in projruns),"repeated_provider_token_footprint":sum(r["outline_repeated_provider_token_footprint"] for r in projruns)}}
 metric_names=("generation_requests","input_token_counter_external_calls","tool_calls","reads","searches","edit_attempts","accepted_edits","rejected_edits","checks","tests","invalid_tools","host_adapter_defects","actual_input_tokens","actual_cached_input_tokens","actual_output_tokens","actual_total_tokens","automatic_post_edit_checks")
 totals={k:sum(r["metrics"][k] for r in rows) for k in metric_names}
 save(out/"PAIRWISE-REPLICATION.json",{"schema":"alva.cl-rep-01.pairwise.v1","primary_definition":"C1 ordinal < C0 ordinal AND C1 pre-edit provider tokens < C0; missing edit is infinity","comparisons":pairs,"exploratory_proportions":{"overall":{"numerator":total,"denominator":6,"proportion":total/6},"by_task":{k:{"numerator":v,"denominator":2,"proportion":v/2} for k,v in counts.items()}}})
 save(out/"ACTION-TIMING.json",{"schema":"alva.cl-rep-01.action-timing.v1","comparisons":pairs})
 save(out/"CONSTRUCTION-CLOSURE.json",{"schema":"alva.cl-rep-01.construction-closure.v1","runs":closure})
 save(out/"REPAIR-HEADROOM.json",{"schema":"alva.cl-rep-01.repair-headroom.v1","runs":headroom})
 save(out/"PROJECTION-ACCOUNTING.json",projection)
 save(out/"RESULTS.json",{"schema":"alva.cl-rep-01.results.v1","status":"CLOSED_COMPLETE","primary_classification":primary,"additional_classifications":modifiers,"discovery_runs_in_counts":0,"replication_runs":12,"pairwise_comparisons":6,"paired_earlier_counts":counts,"provider_usage":totals,"task_results":[{"slot":r["id"],"repetition":r["repetition"],"task":r["task"],"condition":r["condition"],"final_check":r["final_check"],"task_correctness":r["final_task_correctness"],"B1_B11":r["B1_B11"],"C1_C11":r["C1_C11"],"total_tokens":r["metrics"]["actual_total_tokens"],"stop_reason":r["stop_reason"]} for r in rows],"raw_archives":archives,"automatic_retries":0,"replacement_runs":0,"extra_runs":0,"significance_test":False})
 lines=["# CL-REP-01 — Exact Replication of Compact Projection Signal","",f"Primary disposition: `{primary}`.",""]
 if modifiers: lines.append("Additional classification: "+", ".join(f"`{m}`" for m in modifiers)+".\n")
 lines += ["| Rep | Task | C0 edit/tokens | C1 edit/tokens | Paired earlier |","|---:|---|---:|---:|---|"]
 for p in pairs:
  fmt=lambda x: "none" if x["first_edit_ordinal"] is None else f"{x['first_edit_ordinal']} / {x['pre_edit_actual_provider_tokens']:,}"
  lines.append(f"| {p['repetition']} | {p['task']} | {fmt(p['C0'])} | {fmt(p['C1'])} | {str(p['paired_earlier_action']).lower()} |")
 lines += ["",f"Exploratory paired-earlier proportion: {total}/6. W02-1: {counts['W02-1']}/2; W02-2: {counts['W02-2']}/2; W02-3: {counts['W02-3']}/2.","","The discovery runs are excluded. This small independent replication provides no superiority or significance claim.",""]
 (out/"REPORT.md").write_text("\n".join(lines),encoding="utf-8",newline="\n")
 print(json.dumps({"primary":primary,"modifiers":modifiers,"counts":counts,"usage":totals},indent=2))
if __name__=="__main__": main()
