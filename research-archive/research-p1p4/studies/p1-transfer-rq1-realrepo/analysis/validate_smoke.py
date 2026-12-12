"""Inspect excluded smoke infrastructure/fidelity, never tune by task effects."""
import hashlib
import json
from pathlib import Path
from renderers import render
from transfer_runtime import encoded

ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    settings=json.loads((ROOT/'protocol/DEVELOPMENT-SETTINGS.json').read_text())
    slots=json.loads((ROOT/'protocol/SMOKE-SCHEDULE.json').read_text())
    binding=json.loads((ROOT/'treatment/NORMAL-RENDERER-BINDING.json').read_text())
    # Exact field is deliberately resolved from the frozen artifact, not an
    # independently retyped version of the upstream template.
    template=binding['template']
    summaries=[]
    for slot in slots:
        root=Path(settings['nas_root'])/slot['slot_id']
        manifest=json.loads((root/'ARCHIVE-MANIFEST.json').read_text())
        for item in manifest:
            p=root/item['path'];assert p.stat().st_size==item['bytes'] and sha(p)==item['sha256']
        result=json.loads((root/'RESULT.json').read_text())
        assert result['status']=='TERMINAL' and result['slot']==slot
        requests=list((root/'provider').glob('request-???-sent.json'))
        responses=list((root/'provider').glob('request-???-response.json'))
        observations=list((root/'provider').glob('observation-*.json'))
        assert len(requests)==len(responses)==result['generation_requests']==len(result['usage'])
        assert requests and observations
        for p in observations:
            row=json.loads(p.read_text());text,atoms=render(row['raw'],template,slot['arm'])
            assert text==row['rendered'] and atoms==row['canonical']
            assert hashlib.sha256(encoded(atoms)).hexdigest()==row['canonical_sha256']
        models=sorted({u['model'] for u in result['usage']})
        summaries.append({'slot_id':slot['slot_id'],'provider':slot['provider'],'arm':slot['arm'],'instance_id':slot['instance_id'],'status':'PASS','provider_requests':len(requests),'observations_validated':len(observations),'actual_model_ids':models,'archive_files':len(manifest),'archive_bytes':sum(i['bytes'] for i in manifest),'archive_manifest_sha256':sha(root/'ARCHIVE-MANIFEST.json'),'evaluation_pipeline_status':result['evaluation']['status']})
    operative=Path('/srv/alva/execution/p1-transfer/development/studies/p1-transfer-rq1-realrepo/analysis')
    out={'status':'PASS','phase':'NON_SCIENTIFIC_DEVELOPMENT','development_commit':'2899265666f3ecbe264e10d96f820eeb735a9646','operative_code_hashes':{name:sha(operative/name) for name in ['run_transfer.py','transfer_runtime.py','renderers.py']},'slots':summaries,'scientific_sessions':0,'treatment_tuning_from_performance':False,'generation_calls_by_validator':0}
    (ROOT/'environment/SMOKE-VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','smoke_sessions':len(summaries),'provider_requests':sum(s['provider_requests'] for s in summaries)}))

if __name__=='__main__': main()
