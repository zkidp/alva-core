"""Independent arithmetic and binding checks; no network or provider imports."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--raw',type=Path,required=True);args=ap.parse_args()
    obs=read('OBSERVATION-RENDER-CENSUS.json');summary=read('REPRESENTATION-STRENGTH.json');sessions=read('BUDGET-SESSIONS.json');req=read('BUDGET-REQUEST-LEDGER.json');binding=read('INPUT-BINDINGS.json')
    checks={}
    checks['frozen_input_hashes']=all(digest(ROOT/p)==s for p,s in binding['files'].items())
    checks['slots_scientific_invalid']=len(sessions)==96 and sum(s['status']=='TERMINAL' for s in sessions)==95 and next(s for s in sessions if s['slot_id']=='formal-013')['status']=='INFRA_INVALID'
    checks['terminals']=collections.Counter(s['terminal'] for s in sessions)=={'TOKEN_CAP':61,'Submitted':34,None:1}
    checks['observation_census']=len(obs)==1863 and sum(o['normal_bytes'] for o in obs)==5001041 and sum(o['compact_bytes'] for o in obs)==5203128
    checks['inverse_and_shorter']=all(o['inverse_pass'] for o in obs) and sum(o['compact_bytes']<o['normal_bytes'] for o in obs)==3
    checks['occurrences']=sum(len(o['delivered_request_ordinals']) for o in obs)==14808 and sum(not o['delivered_request_ordinals'] for o in obs)==72
    checks['no_token_proxy']=all(o['token_difference'] is None for o in obs)
    checks['requests_and_admission']=len(req)==1455 and all(r['pre_total']<240000 and r['configured_output_max']==8192 for r in req)
    checks['crossing_actions']=sum(r['post_total']>=240000 for r in req)==65 and sum(r['dispatched_actions'] for r in req if r['post_total']>=240000)==76
    # Independently reconcile source RESULT ledgers, not analyzer summaries.
    checks['raw_usage_reconciliation']=True
    for s in sessions:
        raw=json.loads((args.raw/s['slot_id']/'RESULT.json').read_text(encoding='utf-8'))
        if s['status']=='TERMINAL':
            checks['raw_usage_reconciliation'] &= sum(u['total'] for u in raw['usage'])==s['actual_total'] and raw['evaluation']['resolved']==s['resolved']
            rr=[r for r in req if r['slot_id']==s['slot_id']]
            checks['raw_usage_reconciliation'] &= all(r['usage']=={k:u[k] for k in ('input','cached','output','total')} for r,u in zip(rr,raw['usage']))
    case=read('FIXED-CASE-EVIDENCE.json')
    checks['fixed_case_inputs']=digest(ROOT/case['rows_file'])==case['rows_sha256'] and all(digest(ROOT/g['source_path'])==g['sha256'] for g in case['groups'])
    checks['fixed_case_count']=len(case['sessions'])==6 and len(case['groups'])==2
    wire=read('FIXED-HISTORY-REQUEST-BYTES.json'); ws=read('FIXED-HISTORY-SUMMARY.json')
    checks['fixed_history_wire_reconciliation']=len(wire)==ws['actual_payload_byte_matches']==1455 and sum(r['normal_request_wire_bytes'] for r in wire)==ws['overall']['normal_bytes'] and sum(r['compact_request_wire_bytes'] for r in wire)==ws['overall']['compact_bytes'] and all(r['token_effect'] is None for r in wire)
    checks['prior_documents_bound']=len(read('PRIOR-STUDY-BINDINGS.json')['files'])==8
    result={'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'generation_calls':0,'input_token_calls':0,'new_scientific_sessions':0,'assistance':'Codex-assisted analysis/code/writing; not AI-free development','limitations':['Exact alternate token effect not identified','RQ2 numeric failing input/output not reconstructed','No causal mediation or extra-budget counterfactual','Prior studies remain distinct populations']}
    (HERE/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2));assert all(checks.values())
if __name__=='__main__':main()
