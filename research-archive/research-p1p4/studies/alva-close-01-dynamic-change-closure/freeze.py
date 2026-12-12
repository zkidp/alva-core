import argparse,hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1]
def sh(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n",newline="\n")
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--private-root",type=Path,required=True);x=a.parse_args();z=json.loads((H/"ZERO-MODEL-VALIDATION.json").read_text());m=json.loads((H/"EVALUATION-POOL-MANIFEST.json").read_text());assert z["status"]==m["status"]=="PASS"
 schedule=[]
 for i,t in enumerate(m["tasks"]):
  order=["BASELINE","ALVA_CLOSURE"] if i%2==0 else ["ALVA_CLOSURE","BASELINE"]
  for arm in order:schedule.append({"ordinal":len(schedule)+1,"id":f"{t['id']}-{arm}","task":t["id"],"arm":arm,"stage":1 if i<4 else 2,"family":t["family"],"program_change_family":t["program_change_family"]})
 cfg={"model":"gpt-5.6-luna","reasoning":"high","responses_endpoint":"https://api.openai.com/v1/responses","counter_endpoint":"https://api.openai.com/v1/responses/input_tokens","limits":{"requests":24,"tools":80,"tokens":240000,"output":8192,"bytes":131072,"wall":1800,"timeout":180}}
 paths=["prototype.py","run_slot.py","build_pools.py","SYSTEM-PROMPT.txt"]
 out={"schema":"alva.close-01.execution-freeze.v1","research_start":"9053d569b23c36e7be8b51a10c5d9ff91d37effb","branch":"codex/alva-close-01-dynamic-change-closure","private_sha256":sh(x.private_root/"PRIVATE-FREEZE.json"),"runtime":{p:sh(H/p) for p in paths},"config":cfg,"schedule":schedule,"stage1_runs":8,"stage2_runs":40,"total_runs":48,"model_execution":"NOT_STARTED"};save(H/"EXECUTION-FREEZE.json",out);print(json.dumps({"status":"PASS","runs":48,"private":out["private_sha256"]}))
