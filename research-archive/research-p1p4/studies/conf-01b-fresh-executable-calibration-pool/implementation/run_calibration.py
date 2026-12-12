"""Frozen prospective CAL2 execution runner. CONF-01B never invokes main()."""
from __future__ import annotations
import argparse,json,time,urllib.error,urllib.request
from pathlib import Path
from contract_engine import canonical,sha
from provider_contract import counter_body
from session_runner import Slot,write_once
from token_admission import ENDPOINT as COUNT_ENDPOINT,admit,parse_count
RESPONSES_ENDPOINT='https://api.openai.com/v1/responses'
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
 def generate(self,request,timeout):
  status,raw,rid=self.post(RESPONSES_ENDPOINT,request,timeout)
  if status!=200:raise RuntimeError('PROVIDER_HTTP_'+str(status))
  try:value=json.loads(raw)
  except Exception as e:raise RuntimeError('PROVIDER_INVALID_JSON') from e
  if value.get('status')!='completed' or not isinstance(value.get('output'),list):raise RuntimeError('PROVIDER_RESPONSE_CONTRACT')
  usage=value.get('usage')
  if not isinstance(usage,dict) or type(usage.get('total_tokens')) is not int:raise RuntimeError('PROVIDER_USAGE_MISSING')
  return value,{'http_status':status,'request_id':rid,'response_sha256':sha(raw),'usage':usage}
def execute_slot(package,row,binary,audit_root,provider):
 slot=Slot(package,binary,row['arm'],row['slot'],row['replicate'],audit_root);cumulative=0;terminal=None;started=time.monotonic()
 try:
  while terminal is None:
   request,_=slot.request();ordinal=slot.common.provider_requests
   count,creceipt=provider.count(request);decision=admit(ordinal,cumulative,count);write_once(slot.archive/'requests'/f'{ordinal:03d}.count.json',{'request_sha256':sha(canonical(request)),'counter':creceipt,'admission':decision})
   if not decision['admit']:terminal='TOKEN_ADMISSION_CAP';break
   response,receipt=provider.generate(request,max(1,1800-(time.monotonic()-started)));write_once(slot.archive/'requests'/f'{ordinal:03d}.response.json',{'response_id':response.get('id'),'model':response.get('model'),'receipt':receipt,'output':response['output']})
   usage=receipt['usage'];cumulative+=usage['total_tokens'];slot.events.provider_request(usage.get('input_tokens',0),usage.get('output_tokens',0))
   if response.get('model')!='gpt-5.6-luna':raise RuntimeError('PROVIDER_MODEL_MISMATCH')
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
  write_once(slot.archive/'INFRASTRUCTURE-HOLD.json',{'status':'INFRASTRUCTURE_INVALID','error':type(e).__name__,'message':str(e),'response_content_received':'UNKNOWN_FAIL_CLOSED'});raise
 finally:slot.close()
def main():
 p=argparse.ArgumentParser();p.add_argument('--private-packages',type=Path,required=True);p.add_argument('--execution-spec',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--audit-root',type=Path,required=True);p.add_argument('--key-file',type=Path,required=True);p.add_argument('--authorization',required=True);a=p.parse_args()
 if a.authorization!='CALIBRATION_EXECUTION_AUTHORIZED_V2':raise SystemExit('NOT_AUTHORIZED')
 spec=json.loads(a.execution_spec.read_text());packages={p.stem:json.loads(p.read_text()) for p in a.private_packages.glob('*.json')};provider=Provider(load_key(a.key_file));a.audit_root.mkdir(parents=True,exist_ok=False)
 for row in spec['schedule']:execute_slot(packages[row['template_id']],row,a.binary,a.audit_root,provider)
if __name__=='__main__':main()
