"""Extract the two user-fixed cases; never inspect hidden model reasoning."""
import json
import hashlib
from pathlib import Path
from analyze import HERE, ROOT, dump, sha
BASE=ROOT/'studies/alva-substrate-studies-v2/formal-luna-v2/repair-01/completed-results'
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def main():
    path=BASE/'FORMAL-SESSION-RESULTS-COMPLETE.jsonl'; selected=[];line_hashes={}
    for ordinal,line in enumerate(path.open(encoding='utf-8'),1):
        if 'SS2-V2R1-S02-C000' not in line and 'SS3-V2R1-S06-C000' not in line:continue
        r=json.loads(line)
        if not ((r['candidate_id']=='SS2-V2R1-S02-C000' and r['replicate']==1 and r['arm'] in ('R','S')) or (r['candidate_id']=='SS3-V2R1-S06-C000' and r['interleaving']=='CONCURRENT')):continue
        events=[];initial={};public='';request=0
        for histno,h in enumerate(r['history'],1):
            if h.get('role')=='user' and not public:public='\n'.join(p.get('text','') for p in h['content'])
            if h.get('type')=='function_call':
                request+=1
                events.append({'history_ordinal':histno,'function_call_ordinal':request,'name':h['name'],'arguments':json.loads(h['arguments']),'arguments_sha256':hashlib.sha256(h['arguments'].encode()).hexdigest(),'call_id':h['call_id']})
            elif h.get('type')=='function_call_output':
                match=next(e for e in events if e['call_id']==h['call_id'])
                match.update({'result':json.loads(h['output']),'output_sha256':hashlib.sha256(h['output'].encode()).hexdigest(),'output_history_ordinal':histno})
                if not initial and 'files' in match['result']:initial=match['result']['files']
        for e in events:e.pop('call_id')
        selected.append({'session_id':r['session_id'],'candidate_id':r['candidate_id'],'arm':r['arm'],'replicate':r['replicate'],'interleaving':r['interleaving'],'writer':r['agent_role'],
            'row_line':ordinal,'row_sha256':hashlib.sha256(line.encode()).hexdigest(),'public_request':public,'public_request_sha256':hashlib.sha256(public.encode()).hexdigest(),
            'initial_files':initial,'initial_state_sha256':r['initial_state_sha256'],'final_state_sha256':r['final_state_sha256'],'verification':r['verification'],'events':events})
    groups=[]
    for arm in ('A','G'):
        p=BASE/'integration-state'/f'SS3-V2R1-S06-C000--CONCURRENT--{arm}.json';g=json.loads(p.read_text(encoding='utf-8'))
        tree=BASE/'integrations'/f'SS3-V2R1-S06-C000-CONCURRENT-{arm}'
        groups.append({'arm':arm,'source_path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'state':g,'final_files':{x.relative_to(tree).as_posix():x.read_text(encoding='utf-8') for x in sorted(tree.rglob('*.alva'))}})
    dump('FIXED-CASE-EVIDENCE.json',{'selection':'User-fixed before this extraction; post-hoc illustration, not random sample','rows_file':path.relative_to(ROOT).as_posix(),'rows_sha256':sha(path),'sessions':selected,'groups':groups,'recovery_contract_path':'studies/alva-substrate-studies-v2/pilot-luna-v2/run_pilot.py','recovery_contract_sha256':sha(ROOT/'studies/alva-substrate-studies-v2/pilot-luna-v2/run_pilot.py'),'hidden_failing_input':'Not extracted; predicates only. No invented failing input.'})
    print('Extracted',len(selected),'sessions and',len(groups),'fixed groups; reasoning omitted')
if __name__=='__main__':main()
