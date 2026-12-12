import argparse,json
from pathlib import Path
H=Path(__file__).resolve().parent
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--evidence",type=Path,required=True);x=a.parse_args();f=json.loads((H/"EXECUTION-FREEZE.json").read_text());rows=[]
 for s in f["schedule"]:
  if s["stage"]!=1:continue
  p=x.evidence/s["id"]/"mechanical-status.json";v=json.loads(p.read_text()) if p.exists() else {};rows.append({"id":s["id"],"present":p.exists(),"invalid":v.get("invalid"),"stop":v.get("stop")})
 ok=len(rows)==8 and all(r["present"] and not r["invalid"] for r in rows);out={"status":"PASS_CONTINUE_STAGE2" if ok else "HOLD_ALVA_CLOSE_01_STAGE1","mechanical_rows":rows,"correctness_inspected":False};(H/"STAGE1-VALIDATION.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",newline="\n");print(json.dumps(out,indent=2));raise SystemExit(0 if ok else 1)
