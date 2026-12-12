"""Fixed-history local wire-byte comparison, NOT hypothetical provider usage."""
import argparse
import copy
import importlib.util
import json
from analyze import HERE, STUDY, load, dump, summarize, dist
from pathlib import Path
def wire(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def value_bytes(s):return len(json.dumps(s,ensure_ascii=False,separators=(',',':')).encode())
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--raw',type=Path,required=True);a=ap.parse_args()
    spec=importlib.util.spec_from_file_location('renderer',STUDY/'analysis/renderers.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
    rows=[]
    for session in load(HERE/'BUDGET-SESSIONS.json'):
        if session['status']!='TERMINAL':continue
        d=a.raw/session['slot_id']/'provider';observations={}
        for p in d.glob('observation-*.json'):
            o=load(p);n=r.restore_normal(o['canonical']);c=r.compact_from_normal(n)
            observations[o['action']['tool_call_id']]=(n,c)
        for p in sorted(d.glob('request-???.json')):
            payload=load(p);assert wire(payload)==p.read_bytes()
            twins=[copy.deepcopy(payload),copy.deepcopy(payload)];parts=[0,0];count=0
            for j,twin in enumerate(twins):
                for item in twin.get('input',twin.get('messages',[])):
                    call=item.get('call_id') if item.get('type')=='function_call_output' else item.get('tool_call_id') if item.get('role')=='tool' else None
                    if call is None:continue
                    key='output' if 'output' in item else 'content'
                    item[key]=observations[call][j];parts[j]+=value_bytes(item[key]);count+=int(j==0)
            actual_index=int(session['arm']=='Compact')
            assert wire(twins[actual_index])==p.read_bytes()
            nb,cb=map(lambda x:len(wire(x)),twins)
            rows.append({'slot_id':session['slot_id'],'model':session['model'],'arm':session['arm'],'request':int(p.stem.split('-')[1]),'observation_occurrences':count,'normal_request_wire_bytes':nb,'compact_request_wire_bytes':cb,'actual_wire_bytes':p.stat().st_size,'normal_observation_value_wire_bytes':parts[0],'compact_observation_value_wire_bytes':parts[1],'actual_observation_value_wire_share':parts[actual_index]/p.stat().st_size,'byte_ratio':cb/nb,'token_effect':None})
    dump('FIXED-HISTORY-REQUEST-BYTES.json',rows)
    sums=lambda rs:{'requests':len(rs),'normal_bytes':sum(r['normal_request_wire_bytes'] for r in rs),'compact_bytes':sum(r['compact_request_wire_bytes'] for r in rs),'actual_observation_wire_fraction':sum(r['normal_observation_value_wire_bytes'] if r['arm']=='Normal' else r['compact_observation_value_wire_bytes'] for r in rs)/sum(r['actual_wire_bytes'] for r in rs),'request_ratio_distribution':dist([r['byte_ratio'] for r in rs])}
    out={'status':'POST_HOC_LOCAL_BYTES_ONLY','definition':'Only archived observation string values replaced in fixed actual request histories; schemas, actions, reasoning and order unchanged. Full JSON wire serialization, includes quotes/escapes; not provider tokenizer input and not alternate trajectory cost.','overall':sums(rows),'by_model':{m:sums([r for r in rows if r['model']==m]) for m in ('openai','deepseek')},'actual_payload_byte_matches':len(rows),'generation_calls':0,'input_token_calls':0}
    dump('FIXED-HISTORY-SUMMARY.json',out);print(json.dumps(out,indent=2))
if __name__=='__main__':main()
