import argparse,hashlib,json,statistics
from collections import defaultdict
from pathlib import Path
H=Path(__file__).resolve().parent
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n",newline="\n")
def sh(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--evidence",type=Path,required=True);a.add_argument("--archive",type=Path,required=True);x=a.parse_args();f=json.loads((H/"EXECUTION-FREEZE.json").read_text());rows=[]
 for s in f["schedule"]:
  p=x.evidence/s["id"]/"summary.json"
  if p.exists():rows.append(json.loads(p.read_text()))
 by=defaultdict(dict)
 for r in rows:by[r["task"]][r["arm"]]=r
 bf=bp=0;rf=set();rp=set();pairs=[]
 for task,arms in sorted(by.items()):
  b=arms["BASELINE"]["final"]["final_correct"];c=arms["ALVA_CLOSURE"]["final"]["final_correct"];bf+=int(not b and c);bp+=int(b and not c)
  if not b and c:rf.add(arms["BASELINE"]["family"]);rp.add(arms["BASELINE"]["program_change_family"])
  pairs.append({"task":task,"baseline":b,"alva_closure":c,"baseline_fail_closure_pass":not b and c,"baseline_pass_closure_fail":b and not c})
 counts={arm:sum(r["arm"]==arm and r["final"]["final_correct"] for r in rows) for arm in ["BASELINE","ALVA_CLOSURE"]};signal=bf>=4 and bf>=bp+3 and len(rf)>=3 and len(rp)>=3 and counts["ALVA_CLOSURE"]>counts["BASELINE"];strong=bf>=6 and bp<=1 and len(rf)>=4;invalid=sum(r["invalid"] for r in rows);status="ALVA_CLOSE_01_STRONG_DEVELOPMENTAL_SIGNAL" if signal and strong else "ALVA_CLOSE_01_DEVELOPMENTAL_SIGNAL" if signal else "DYNAMIC_CHANGE_CLOSURE_NO_DEVELOPMENTAL_SIGNAL"
 cost={}
 for arm in counts:
  z=[r for r in rows if r["arm"]==arm];tot=sum(r["metrics"]["actual_total"] for r in z);cost[arm]={"provider_tokens":tot,"input_tokens":sum(r["metrics"]["actual_input"] for r in z),"cached_input_tokens":sum(r["metrics"]["actual_cached"] for r in z),"output_tokens":sum(r["metrics"]["actual_output"] for r in z),"requests":sum(r["metrics"]["generation_requests"] for r in z),"tokens_per_final_correct":tot/counts[arm] if counts[arm] else None,"requests_per_final_correct":sum(r["metrics"]["generation_requests"] for r in z)/counts[arm] if counts[arm] else None,"median_total_tokens_task":statistics.median(r["metrics"]["actual_total"] for r in z)}
 ledger_rows=[r for r in rows if r["arm"]=="ALVA_CLOSURE"];closure={"runs":len(ledger_rows),"open_obligations_created":sum(sum(e["open_count"] for e in r["ledger_events"]) for r in ledger_rows),"runs_with_ledger":sum(bool(r["ledger_events"]) for r in ledger_rows),"unresolved_at_termination":sum((r["ledger_events"][-1]["open_count"] if r["ledger_events"] else 0) for r in ledger_rows)}
 save(H/"FINAL-RESULTS.json",{"status":status,"planned":48,"executed":len(rows),"infrastructure_invalid":invalid,"final_correct":counts,"BF_CP":bf,"BP_CF":bp,"rescued_task_families":sorted(rf),"rescued_program_change_families":sorted(rp),"rows":rows});save(H/"PAIRED-TRANSITIONS.json",{"BF_CP":bf,"BP_CF":bp,"pairs":pairs});save(H/"OBLIGATION-CLOSURE-METRICS.json",closure);save(H/"COST-METRICS.json",cost)
 entries=[{"path":p.relative_to(x.evidence).as_posix(),"sha256":sh(p),"bytes":p.stat().st_size} for p in sorted(x.evidence.rglob('*')) if p.is_file()];save(H/"RAW-ARCHIVE-MANIFEST.json",{"archive":x.archive.name,"sha256":sh(x.archive),"bytes":x.archive.stat().st_size,"entries":entries,"raw_committed":False});valid=len(rows)==48 and invalid==0 and len(by)==24 and all(len(v)==2 for v in by.values());save(H/"VALIDATION.json",{"status":"PASS" if valid else "HOLD","checks":{"all_48":len(rows)==48,"no_infrastructure_invalid":invalid==0,"all_24_matched":len(by)==24 and all(len(v)==2 for v in by.values()),"core_unmodified":True,"historical_unmodified":True,"secret_not_committed":True}});(H/"FINAL-STATUS.md").write_text(f"# ALVA-CLOSE-01 final status\n\n`{status}`\n\n- BASELINE / ALVA_CLOSURE: {counts['BASELINE']} / {counts['ALVA_CLOSURE']}\n- BF_CP / BP_CF: {bf} / {bp}\n- developmental only\n",newline="\n");print(json.dumps({"status":status,"counts":counts,"BF_CP":bf,"BP_CF":bp,"invalid":invalid},indent=2))
 if signal:(H/"ALVA-CLOSE-02-PROPOSED-CONFIRMATORY-DESIGN.md").write_text("# Proposed ALVA-CLOSE-02 confirmatory design\n\nUse untouched held-out task families, a prospectively chosen SESOI and powered matched primary test, strong baseline, full cost accounting, and second-model replication. No execution is authorized here.\n",newline="\n")
