"""Read-only public result verification; no raw trajectory or provider access."""
import argparse,hashlib,json
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def cb(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def load(p):return json.loads(p.read_bytes())
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);a=p.parse_args();r=a.root;checks={}
 f=load(r/'OUTPUT-FREEZE.json');checks['output_hashes']=all(sha((r/n).read_bytes())==h for n,h in f['artifacts'].items())
 v=load(r/'VALIDATION.json');checks['validation']=v['status']=='CONF_02R5_CALIBRATION_COMPLETE_FROZEN' and not v['failure_count'] and all(v['checks'].values())
 s=load(r/'CALIBRATION-SLOT-RESULTS.json');checks['slot_counts']=len(s['slots'])==s['counts']['scheduled']==s['counts']['disposed']==s['counts']['scientifically_evaluable']==480 and s['counts']['infrastructure_invalid']==s['counts']['not_started']==0
 checks['slot_order']=[x['slot'] for x in s['slots']]==list(range(1,481));checks['scientific_denominator']=all(x['scientifically_evaluable'] and x['correctness_denominator_included'] for x in s['slots'])
 q=load(r/'THRESHOLD-GRID-EVALUATION.json');checks['grid']=q['grid_count']==len(q['rows'])==243 and not q['selection_performed']
 c=load(r/'THREE-ARM-CALIBRATION-CELLS.json');checks['paired']=len(c['templates'])==8 and all(len(x['replicates'])==20 for x in c['templates'])
 freeze=load(r/'CONF-03-INPUT-FREEZE.json');checks['no_decision']=freeze['status']=='READY_FOR_CONF_03_DECISION_ONLY' and not any(freeze[k] for k in ('threshold_selected','delta_i_selected','final_power_decision_run','formal_n_selected','formal_tasks_generated','formal_execution'))
 result={'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'check_count':len(checks),'provider_calls':0}
 print(json.dumps(result));raise SystemExit(0 if result['status']=='PASS' else 2)
