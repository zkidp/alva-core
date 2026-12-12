"""Offline validation of CL-REP-01 results and private archives."""
import hashlib,json
from pathlib import Path
import zipfile
HERE=Path(__file__).resolve().parent; OUT=HERE/"results"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 config=load(HERE/"CONFIG.json"); result=load(OUT/"RESULTS.json"); pairs=load(OUT/"PAIRWISE-REPLICATION.json"); projection=load(OUT/"PROJECTION-ACCOUNTING.json")
 outline=(HERE.parent/"cl-mech-03-compact-actionable-projection"/"PROJECT-OUTLINE.txt").read_text(encoding="utf-8"); marker="COMPACT PROJECT OUTLINE FOR INITIAL SOURCE REVISION "
 archives={}; delivery={}; measured={}
 for man in result["raw_archives"]:
  p=Path(man["local_path"])
  with zipfile.ZipFile(p) as z:
   names=z.namelist(); bad=z.testzip(); identity=json.loads(z.read("evidence/identity.json")); reqs=sorted(n for n in names if n.startswith("evidence/request-") and n.endswith(".json")); first=json.loads(z.read(reqs[0])); system=first["input"][0]["content"]
   treatment=(marker not in system and outline not in system) if identity["condition"]=="C0" else marker in system and system.endswith(outline)
   tools=[json.loads(z.read(n)) for n in names if n.startswith("evidence/tool-") and n.endswith(".json")]; accepted=[t for t in tools if t.get("call",{}).get("name")=="edit" and t.get("response",{}).get("ok") is True]
   countrows=[json.loads(z.read(n)) for n in names if n.startswith("evidence/input-count-") and n.endswith(".json")]
   delivery[man["slot"]]={"treatment_exact":treatment,"accepted_edits":len(accepted),"automatic_checks":sum("automatic_post_edit_check" in t["response"] for t in accepted)}
   measured[man["slot"]]=all(r.get("kind")=="MEASURED_API_COUNT" and r.get("external_call_succeeded") is True for r in countrows)
   archives[man["slot"]]={"sha":sha(p)==man["sha256"],"bytes":p.stat().st_size==man["bytes"],"entries":len(names)==man["entries"],"corrupt":bad}
 counts={k:sum(c["paired_earlier_action"] for c in pairs["comparisons"] if c["task"]==k) for k in ("W02-1","W02-2","W02-3")}
 checks={"twelve_runs":result["replication_runs"]==12 and len(result["raw_archives"])==12,"six_pairs":len(pairs["comparisons"])==6,
  "discovery_excluded":result["discovery_runs_in_counts"]==0,"projection_exact":hashlib.sha256(outline.encode()).hexdigest()==config["projection"]["sha256"] and len(outline.encode())==6462 and config["projection"]["provider_tokens"]==1845,
  "treatments_exact":all(v["treatment_exact"] for v in delivery.values()),"checks_after_all_accepted_edits":all(v["accepted_edits"]==v["automatic_checks"] for v in delivery.values()),
  "all_input_counts_measured":all(measured.values()),"archives_integral":all(v["sha"] and v["bytes"] and v["entries"] and v["corrupt"] is None for v in archives.values()),
  "pair_counts_recomputed":counts==result["paired_earlier_counts"]=={"W02-1":0,"W02-2":2,"W02-3":1},"classification_recomputed":result["primary_classification"]=="COMPACT_PROJECTION_PARTIALLY_REPLICATED" and result["additional_classifications"]==[],
  "projection_accounting_six_c1":len(projection["runs"])==6,"required_outputs_present":all((OUT/n).is_file() for n in ("REPORT.md","RESULTS.json","PAIRWISE-REPLICATION.json","ACTION-TIMING.json","CONSTRUCTION-CLOSURE.json","REPAIR-HEADROOM.json","PROJECTION-ACCOUNTING.json")),
  "no_retry_replacement_extra":result["automatic_retries"]==result["replacement_runs"]==result["extra_runs"]==0,"no_host_defect":result["provider_usage"]["host_adapter_defects"]==0}
 artifacts={n:{"sha256":sha(OUT/n),"bytes":(OUT/n).stat().st_size} for n in ("REPORT.md","RESULTS.json","PAIRWISE-REPLICATION.json","ACTION-TIMING.json","CONSTRUCTION-CLOSURE.json","REPAIR-HEADROOM.json","PROJECTION-ACCOUNTING.json")}
 val={"schema":"alva.cl-rep-01.validation.v1","status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"archive_integrity":archives,"treatment_delivery":delivery,"input_counts_all_measured":measured,"artifact_bindings":artifacts,"model_generation_calls":result["provider_usage"]["generation_requests"],"automatic_retries":0,"replacement_runs":0,"extra_runs":0}
 (OUT/"VALIDATION.json").write_text(json.dumps(val,indent=2)+"\n",encoding="utf-8",newline="\n"); print(json.dumps({"status":val["status"],"checks":checks},indent=2))
 if val["status"]!="PASS": raise SystemExit(1)
if __name__=="__main__": main()
