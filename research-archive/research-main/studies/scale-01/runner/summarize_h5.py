"""Verify and summarize only this session's new public H5 artifacts."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from score_wp5 import ARMS,SIZES


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(folder):
    rows=json.loads((folder/'results.json').read_bytes())
    tasks=json.loads((folder/'public-tasks.json').read_bytes())
    expected={(t['id'],s,a) for t in tasks for s in SIZES for a in ARMS}
    assert len(rows)==72 and len(expected)==72
    assert {(r['task'],r['size'],r['arm']) for r in rows}==expected
    assert len({(r['task'],r['size'],r['arm']) for r in rows})==72
    details=[]
    for r in rows:
        if r['status'] in ('PASS','INCOMPLETE'):
            assert r['context_tokens']==sum(c['tokens'] for c in r['components'].values())
            assert r['context_bytes']==sum(c['bytes'] for c in r['components'].values())
            cell=folder/(r['task']+'-'+r['size']+'-'+r['arm'])
            assert sha(cell/'navigation.json')==r['navigation_sha256']
            calls=json.loads((cell/'calls.json').read_bytes())
            canonical=json.dumps(calls,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
            assert hashlib.sha256(canonical).hexdigest()==r['call_sequence_sha256']
            assert r['source_unchanged'] and r['navigation_file_unchanged']
            if r['status']=='PASS':
                assert r['independent_acceptance']=='PASS'
                assert r['publication']['fresh_authority_matches'] is True
        details.append({k:r.get(k) for k in ('task','size','arm','status','reason','context_tokens',
                                           'candidate_cap_triggered','page_cap_triggered','missing_public_evidence')})
    s4=[r for r in rows if r['size']=='S4']; xd=[r for r in s4 if r['category'] in ('X','D')]
    def caps(part):
        return {'denominator':len(part),'candidate_cap':sum(r['candidate_cap_triggered'] for r in part),
                'page_cap':sum(r['page_cap_triggered'] for r in part),
                'either_cap':sum(r['candidate_cap_triggered'] or r['page_cap_triggered'] for r in part),
                'incomplete_due_to_caps':sum(r['status']=='INCOMPLETE' and 'CAP' in (r.get('reason') or '') for r in part)}
    result={'synthetic_only':True,'cells':72,'status_counts':dict(Counter(r['status'] for r in rows)),
            'incomplete_reason_counts':dict(Counter(r.get('reason') for r in rows if r['status']=='INCOMPLETE')),
            'by_class_arm':{cat:{a:dict(Counter(r['status'] for r in rows if r['category']==cat and r['arm']==a)) for a in ARMS} for cat in ('L','X','D')},
            's4_all':caps(s4),'s4_xd':caps(xd),
            'all_rows_verified':True,'model_api_calls':0,'cells_table':details,
            'results_sha256':sha(folder/'results.json'),'score_sha256':sha(folder/'score.json'),
            'arithmetic_sha256':sha(folder/'arithmetic-check.json')}
    (folder/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path)
    print(json.dumps(summarize(p.parse_args().folder),ensure_ascii=False,indent=2))
