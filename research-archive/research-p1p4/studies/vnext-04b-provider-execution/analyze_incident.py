"""Read-only derivation plus exclusive incident sealing; never retries an API call."""
import argparse
import collections
import json
import sys
import zipfile
from pathlib import Path
sys.dont_write_bytecode=True
from run import FROZEN,START,HERE
from harness import read,save,files,digest,encoded


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--evidence',required=True,type=Path)
    args=parser.parse_args();root=args.evidence.resolve()
    schedule=read(FROZEN/'freeze/SCHEDULE.json')
    byordinal={s['ordinal']:s for s in schedule}
    attempts=[]
    for path in sorted(root.glob('episodes/*/attempts/*.started.json')):
        ordinal=int(path.parent.parent.name);row=byordinal[ordinal]
        number=path.name.split('.')[0]
        req=path.with_name(number+'.request.json')
        key='M' if row['arm']=='M' else 'M_Csnap'
        expected=next(b for b in read(FROZEN/'freeze/BOUNDARY-SNAPSHOT-MANIFEST.json')['cases'] if b['case_id']==row['case_id'])[key+'_input_sha256']
        assert digest(req.read_bytes())==expected
        payload=read(req)
        assert payload['model']=='gpt-5.6-luna' and payload['reasoning_effort']=='high'
        assert payload['parallel_tool_calls'] is False and payload['max_completion_tokens']==8192
        receiptpath=path.with_name(number+'.receipt.json')
        receipt=read(receiptpath) if receiptpath.exists() else None
        if receipt:
            response=path.with_name(number+'.response.raw')
            assert digest(response.read_bytes())==receipt['response_sha256']
            error=read(response)['error']
            assert receipt['http_status']==400 and receipt['usage'] is None
            assert error['param']=='reasoning_effort'
            assert 'Function tools with reasoning_effort are not supported for gpt-5.6-luna' in error['message']
            state='HTTP_400_REQUEST_CONTRACT_REJECTED'
        else:
            state='UNKNOWN_PROVIDER_OUTCOME'
            save(path.with_name(number+'.interruption.json'),{'status':state,'response_received':False,
                 'usage':None,'retry':False,'reason':'Operator stopped the execution process after identifying repeated deterministic request-contract rejection.'})
        attempts.append({'schedule_ordinal':ordinal,'case_id':row['case_id'],'arm':row['arm'],
                         'request_sha256':expected,'state':state,'usage':None,
                         'response_sha256':receipt['response_sha256'] if receipt else None})
    assert len(attempts)==73 and len({a['schedule_ordinal'] for a in attempts})==73
    assert collections.Counter(a['state'] for a in attempts)=={'HTTP_400_REQUEST_CONTRACT_REJECTED':72,'UNKNOWN_PROVIDER_OUTCOME':1}
    assert not list(root.glob('episodes/*/tools/*.json'))
    assert len(list(root.glob('episodes/*/result.json')))==72
    result={'status':'HOLD_API_REQUEST_CONTRACT_INCIDENT_01','freeze_commit':START,
            'planned_episodes':192,'attempts_started':73,'http_400_receipts':72,'pending_unknown_outcome':1,
            'episodes_not_started':119,'usable_model_responses_received':0,'model_tool_calls_executed':0,
            'usage_total_tokens':None,'usage_output_tokens':None,'usage_complete':False,
            'automatic_retries':0,'replacements':0,'budget_resets':0,
            'source_first_request_bytes_verified':73,
            'primary_effect':'NOT_ESTIMABLE_FROM_MODEL_RESPONSES',
            'cause':'Frozen Chat Completions requests combine function tools with reasoning_effort high, rejected by this model endpoint.',
            'not_a_model_performance_failure':True,
            'repair_boundary':'Responses conversion changes HTTP wire bytes; no conversion, lower reasoning, retry or budget reset performed.',
            'attempts':attempts}
    save(root/'INCIDENT-01.json',result)
    status={a['schedule_ordinal']:a['state'] for a in attempts}
    table=[]
    for tid in sorted({s['task_id'] for s in schedule}):
        entries=[{**s,'status':status.get(s['ordinal'],'NOT_STARTED')} for s in schedule if s['task_id']==tid]
        table.append({'task_id':tid,'family':tid.split('-')[0],'score_M':None,'score_MCsnap':None,
                      'D_task':None,'reason':'No usable model responses; contract incident prevents a mechanism comparison.',
                      'episodes':entries})
    save(root/'TASK-PAIRED-STATUS.json',table)
    save(HERE/'results/INCIDENT-01.json',result)
    save(HERE/'results/TASK-PAIRED-STATUS.json',table)
    save(HERE/'results/PAIRED-SUMMARY.json',{'overall_paired_mean':None,'families':{f'F{i}':None for i in range(1,7)},
         'F1_F5_recovery_only':None,'F6_controls':None,'status':'NOT_ESTIMABLE',
         'reason':'0 usable model responses; incomplete schedule; do not reinterpret retained boundary evaluator failures as model effectiveness evidence.'})
    manifest=files(root)
    save(HERE/'results/EVIDENCE-MANIFEST.json',{'files':manifest,'file_count':len(manifest),'sha256':digest(encoded(manifest))})
    archive=root.parent/'VNEXT-04B-EXECUTION-INCIDENT-01.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for relative in manifest:
            info=zipfile.ZipInfo(relative,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,(root/relative).read_bytes())
    with zipfile.ZipFile(archive) as z:
        assert {n:digest(z.read(n)) for n in z.namelist()}==manifest
    save(HERE/'results/INCIDENT-VALIDATION.json',{'status':'PASS_INCIDENT_EVIDENCE_ONLY','private_files':len(manifest),
         'archive_sha256':digest(archive.read_bytes()),'archive_name':archive.name,'first_request_byte_matches':73,
         'unique_schedule_slots':73,'frozen_inputs_modified':False,'core_modified':False,
         'private_archive_readback_verified':True,'known_model_responses':0,'unknown_attempts':1,
         'model_execution':'STARTED_THEN_HOLD_NOT_COMPLETED'})
    print(json.dumps({k:v for k,v in result.items() if k!='attempts'}))


if __name__=='__main__':main()
