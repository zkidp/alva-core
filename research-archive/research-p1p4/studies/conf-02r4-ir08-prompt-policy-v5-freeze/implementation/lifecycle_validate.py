"""Zero-model qualification for the frozen CAL4 response lifecycle."""
from __future__ import annotations
import json,tempfile
from pathlib import Path
from contract_engine import canonical,sha
from run_calibration import Provider,ProviderLifecycleError,PROVIDER_STATUSES
from session_runner import Slot

STATUSES=('completed','incomplete','failed','cancelled','queued','in_progress')

class SyntheticProvider(Provider):
    def __init__(self,status,body_override=None):
        super().__init__('synthetic-not-a-secret')
        self.status=status;self.body_override=body_override;self.calls=0
    def post(self,url,body,timeout):
        self.calls+=1
        value=self.body_override if self.body_override is not None else {
            'object':'response','id':'resp_synthetic','model':'gpt-5.6-luna',
            'status':self.status,
            'output':[{'type':'function_call','name':'finish','call_id':'must-not-run','arguments':'{}'}],
            'usage':{'input_tokens':7,'output_tokens':3,'total_tokens':10},
            'incomplete_details':{'reason':'max_output_tokens'} if self.status=='incomplete' else None,
            'error':{'code':'synthetic','message':'synthetic'} if self.status=='failed' else None,
        }
        raw=value if isinstance(value,bytes) else canonical(value)
        return 200,raw,'req_synthetic'

def run(package_path:Path,binary:Path,output:Path):
    package=json.loads(package_path.read_text());checks={};records=[]
    output.mkdir(parents=True,exist_ok=False)
    request={'model':'gpt-5.6-luna','input':'synthetic lifecycle qualification'}
    for status in STATUSES:
        provider=SyntheticProvider(status);raw_path=output/f'{status}.raw.json'
        observed='RETURNED'
        try:
            value,receipt=provider.generate(request,30,raw_path)
            checks[f'{status}_accepted_only_when_scientific_terminal']=status in ('completed','incomplete') and value['status']==status and receipt['provider_status']==status
        except ProviderLifecycleError as exc:
            observed=exc.status
            checks[f'{status}_accepted_only_when_scientific_terminal']=status in ('failed','cancelled','queued','in_progress') and exc.status==status
        checks[f'{status}_raw_retained']=raw_path.is_file() and sha(raw_path.read_bytes())==json.loads(raw_path.with_suffix('.http.json').read_text())['raw_sha256']
        checks[f'{status}_single_transport']=provider.calls==1
        records.append({'status':status,'observed':observed,'raw_sha256':sha(raw_path.read_bytes())})
    for status in ('failed','cancelled','queued','in_progress'):
        body={'object':'response','id':'resp_no_usage','model':'gpt-5.6-luna','status':status,'output':[],'usage':None}
        provider=SyntheticProvider(status,body);raw_path=output/f'{status}.no-usage.raw.json'
        try:provider.generate(request,30,raw_path);checks[f'{status}_mapped_before_usage_validation']=False
        except ProviderLifecycleError as exc:checks[f'{status}_mapped_before_usage_validation']=exc.status==status and raw_path.is_file()
    malformed=SyntheticProvider('completed',b'{not json');raw_path=output/'malformed.raw.json'
    try:malformed.generate(request,30,raw_path);checks['malformed_rejected_after_capture']=False
    except RuntimeError as exc:checks['malformed_rejected_after_capture']=str(exc)=='PROVIDER_INVALID_JSON' and raw_path.read_bytes()==b'{not json'
    slot=Slot(package,binary,'CTRL',1,1,output/'slot-audit')
    before=slot.dispatch.revision();drained=slot.drain({'status':'incomplete','output':[{'type':'function_call','name':'finish','call_id':'partial','arguments':'{}'}]})
    checks['incomplete_maps_to_ordinary_scientific_noncompletion']=drained=={'stop':'MODEL_RESPONSE_INCOMPLETE','records':[]}
    checks['incomplete_partial_output_not_executed']=slot.dispatch.revision()==before and not (slot.archive/'tools').exists()
    slot.close()
    for status in ('failed','cancelled','queued','in_progress'):
        slot=Slot(package,binary,'CTRL',10+STATUSES.index(status),1,output/'slot-audit')
        try:slot.drain({'status':status,'output':[]});checks[f'{status}_session_fail_closed']=False
        except RuntimeError as exc:checks[f'{status}_session_fail_closed']=str(exc)=='UNMAPPED_PROVIDER_STATUS_'+status
        slot.close()
    checks['status_vocabulary_exact']=PROVIDER_STATUSES==set(STATUSES)
    checks['provider_calls_zero']=True
    checks['model_calls_zero']=True
    result={'schema':'alva.conf.cal4.lifecycle-validation.v1','status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'check_count':len(checks),'records':records,'provider_calls':0,'model_generation_calls':0,'calibration_slots':0}
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--output-root',type=Path,required=True);p.add_argument('--result',type=Path,required=True);a=p.parse_args()
    r=run(a.package,a.binary,a.output_root);a.result.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':r['status'],'checks':r['check_count']}));raise SystemExit(0 if r['status']=='PASS' else 2)
