"""CAL5: exact prompt-policy rejection is a slot-local scientific terminal."""
from __future__ import annotations
import argparse,json,time,urllib.error,urllib.request
from pathlib import Path
from contract_engine import canonical,sha
from provider_contract import counter_body
from session_runner import Slot,write_once,write_raw_once
from token_admission import ENDPOINT as COUNT_ENDPOINT,admit,parse_count
RESPONSES_ENDPOINT='https://api.openai.com/v1/responses'
PROVIDER_STATUSES={'completed','incomplete','failed','cancelled','queued','in_progress'}
INFRASTRUCTURE_STATUSES={'failed','cancelled','queued','in_progress'}
class ProviderLifecycleError(RuntimeError):
 def __init__(self,status):
  self.status=status;super().__init__('PROVIDER_STATUS_'+status.upper())
class ProviderPromptRejected(RuntimeError):
 def __init__(self,receipt):
  self.receipt=receipt;super().__init__('PROVIDER_PROMPT_REJECTED')
def load_key(path):
 key=path.read_text(encoding='utf-8').strip()
 if not key:raise ValueError('EMPTY_API_KEY')
 return key
class Provider:
 def __init__(self,key):self.key=key
 def post(self,url,body,timeout):
  req=urllib.request.Request(url,data=canonical(body),method='POST',headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=timeout) as r:return r.status,r.read(),r.headers.get('x-request-id')
  except urllib.error.HTTPError as e:return e.code,e.read(),e.headers.get('x-request-id')
 def count(self,request):
  status,raw,rid=self.post(COUNT_ENDPOINT,counter_body(request),120)
  if status!=200:raise RuntimeError('TOKEN_COUNTER_HTTP_'+str(status))
  try:value=json.loads(raw)
  except Exception as e:raise RuntimeError('TOKEN_COUNTER_INVALID_JSON') from e
  return parse_count(value),{'http_status':status,'request_id':rid,'response_sha256':sha(raw),'input_tokens':value['input_tokens']}
 def generate(self,request,timeout,raw_path):
  status,raw,rid=self.post(RESPONSES_ENDPOINT,request,timeout)
  # The exact HTTP body is immutable evidence before any HTTP, JSON, schema,
  # status, model, usage, or output validation can reject it.
  write_raw_once(raw_path,raw)
  write_once(raw_path.with_suffix('.http.json'),{'http_status':status,'request_id':rid,'raw_sha256':sha(raw),'raw_bytes':len(raw)})
  if status!=200:
   # Parse only after immutable raw capture. Only this exact three-field
   # rejection predicate is an ordinary terminal; other HTTP failures retain
   # their inherited infrastructure behavior, including malformed HTTP400.
   if status==400:
    try:error_body=json.loads(raw)
    except (ValueError,UnicodeError):error_body=None
    error=error_body.get('error') if isinstance(error_body,dict) else None
    if isinstance(error,dict) and error.get('type')=='invalid_request_error' and error.get('code')=='invalid_prompt':
     usage=error_body.get('usage')
     valid_usage=isinstance(usage,dict) and all(type(usage.get(k)) is int and usage[k]>=0 for k in ('input_tokens','output_tokens','total_tokens')) and usage['input_tokens']+usage['output_tokens']==usage['total_tokens']
     receipt={'http_status':status,'request_id':rid,'response_sha256':sha(raw),'raw_archive':raw_path.name,'provider_disposition':'PROMPT_POLICY_REJECTED','error_type':error['type'],'error_code':error['code'],'usage':usage if valid_usage else None,'provider_cost_telemetry_missing':not valid_usage}
     raise ProviderPromptRejected(receipt)
   raise RuntimeError('PROVIDER_HTTP_'+str(status))
  try:value=json.loads(raw)
  except Exception as e:raise RuntimeError('PROVIDER_INVALID_JSON') from e
  if not isinstance(value,dict) or value.get('object')!='response':raise RuntimeError('PROVIDER_RESPONSE_SCHEMA')
  lifecycle=value.get('status')
  if lifecycle not in PROVIDER_STATUSES:raise RuntimeError('PROVIDER_RESPONSE_STATUS_UNKNOWN')
  # Infrastructure lifecycle states are mapped by status even when provider
  # usage is absent; they are never mistaken for malformed completed output.
  if lifecycle in INFRASTRUCTURE_STATUSES:raise ProviderLifecycleError(lifecycle)
  if not isinstance(value.get('output'),list):raise RuntimeError('PROVIDER_RESPONSE_OUTPUT_SCHEMA')
  usage=value.get('usage')
  if not isinstance(usage,dict) or type(usage.get('total_tokens')) is not int:raise RuntimeError('PROVIDER_USAGE_MISSING')
  receipt={'http_status':status,'request_id':rid,'response_sha256':sha(raw),'usage':usage,'provider_status':lifecycle,'raw_archive':raw_path.name}
  return value,receipt
def execute_slot(package,row,binary,audit_root,provider):
 slot=Slot(package,binary,row['arm'],row['slot'],row['replicate'],audit_root);cumulative=0;terminal=None;started=time.monotonic()
 try:
  while terminal is None:
   request,_=slot.request();ordinal=slot.common.provider_requests
   count,creceipt=provider.count(request);decision=admit(ordinal,cumulative,count);write_once(slot.archive/'requests'/f'{ordinal:03d}.count.json',{'request_sha256':sha(canonical(request)),'counter':creceipt,'admission':decision})
   if not decision['admit']:terminal='TOKEN_ADMISSION_CAP';break
   raw_path=slot.archive/'requests'/f'{ordinal:03d}.response.raw.json'
   try:response,receipt=provider.generate(request,max(1,1800-(time.monotonic()-started)),raw_path)
   except ProviderPromptRejected as rejected:
    receipt=rejected.receipt
    slot.events.prompt_rejected_request(receipt['usage'])
    write_once(slot.archive/'requests'/f'{ordinal:03d}.response.lifecycle.json',{'status':None,'provider_disposition':'PROMPT_POLICY_REJECTED','terminal':'PROVIDER_PROMPT_REJECTED','receipt':receipt,'provider_output_executed':False})
    terminal='PROVIDER_PROMPT_REJECTED';break
   usage=receipt['usage'];cumulative+=usage['total_tokens'];slot.events.provider_request(usage.get('input_tokens',0),usage.get('output_tokens',0))
   if response.get('model')!='gpt-5.6-luna':raise RuntimeError('PROVIDER_MODEL_MISMATCH')
   lifecycle=response['status'];write_once(slot.archive/'requests'/f'{ordinal:03d}.response.lifecycle.json',{'response_id':response.get('id'),'model':response.get('model'),'receipt':receipt,'status':lifecycle,'output_type':'array','output_count':len(response['output']),'incomplete_reason':(response.get('incomplete_details') or {}).get('reason') if lifecycle=='incomplete' else None})
   if lifecycle=='incomplete':terminal='MODEL_RESPONSE_INCOMPLETE';break
   write_once(slot.archive/'requests'/f'{ordinal:03d}.response.json',{'response_id':response.get('id'),'model':response.get('model'),'receipt':receipt,'output':response['output']})
   calls=[x for x in response['output'] if x.get('type')=='function_call'];slot.history.extend(response['output'])
   if not calls:terminal='MODEL_STOPPED_WITHOUT_FINISH';break
   for item in calls:
    try:args=json.loads(item['arguments'])
    except Exception:args=None
    result=slot.action(item.get('name',''),args,item.get('call_id',''))
    slot.history.append({'type':'function_call_output','call_id':item.get('call_id',''),'output':canonical(result).decode()})
    if result.get('terminal'):terminal=result['terminal'];break
  return slot.finish(terminal or 'UNKNOWN_TERMINAL')
 except Exception as e:
  retained=sorted((slot.archive/'requests').glob('*.response.raw.json'))
  write_once(slot.archive/'INFRASTRUCTURE-HOLD.json',{'status':'INFRASTRUCTURE_INVALID','error':type(e).__name__,'message':str(e),'provider_status':e.status if isinstance(e,ProviderLifecycleError) else None,'response_content_received':'RETAINED_RAW_FIRST' if retained else 'NOT_RECEIVED','retained_raw_responses':[p.name for p in retained]});raise
 finally:slot.close()
def execute_schedule(packages,schedule,binary,audit_root,provider):
 # Policy rejection returns a normal slot result. Every other infrastructure
 # exception propagates and stops this exact same loop without replacement.
 for row in schedule:
  execute_slot(packages[row['template_id']],row,binary,audit_root,provider)
def main():
 p=argparse.ArgumentParser();p.add_argument('--private-packages',type=Path,required=True);p.add_argument('--execution-spec',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--audit-root',type=Path,required=True);p.add_argument('--key-file',type=Path,required=True);p.add_argument('--authorization',required=True);a=p.parse_args()
 if a.authorization!='CALIBRATION_EXECUTION_AUTHORIZED_V5':raise SystemExit('NOT_AUTHORIZED')
 spec=json.loads(a.execution_spec.read_text());packages={p.stem:json.loads(p.read_text()) for p in a.private_packages.glob('*.json')};provider=Provider(load_key(a.key_file));a.audit_root.mkdir(parents=True,exist_ok=False)
 execute_schedule(packages,spec['schedule'],a.binary,a.audit_root,provider)
if __name__=='__main__':main()
