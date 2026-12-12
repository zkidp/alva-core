from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,re,time,urllib.error,urllib.request
from datetime import datetime,timezone
from pathlib import Path
H=Path(__file__).resolve().parent;N3=H.parent/'alva-next-03-stale-attribution-signature-qualification'
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
R=load('n4_runtime',H.parent/'alva-next-01-constrained-edit-discovery'/'calibration_runtime.py');D=load('n4_drain',H.parent/'cl-pilot-01-host-repair-01'/'host_repair.py');B=load('n4_budget',H.parent/'wf-02-common-workflow-repair'/'budget.py');G=load('n4_guard',N3/'revision_guard.py')
def save(p,v):
 with Path(p).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n')
def usage(r):
 u=r.get('usage');d=(u or {}).get('input_tokens_details') or {}
 if not isinstance(u,dict) or any(type(u.get(k)) is not int for k in ['input_tokens','output_tokens','total_tokens']):raise RuntimeError('USAGE_MISSING')
 return {'input':u['input_tokens'],'cached':d.get('cached_tokens',0),'output':u['output_tokens'],'total':u['total_tokens']}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--private-root',type=Path,required=True);ap.add_argument('--credential-file',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--phase',choices=['stage-a','stage-b'],required=True);ap.add_argument('--slot',type=int,required=True);ap.add_argument('--evidence',type=Path,required=True);a=ap.parse_args();f=json.loads(a.manifest.read_text());s=next(x for x in f['schedule'] if x['slot']==a.slot);key=re.search(r'sk-[A-Za-z0-9_-]+',a.credential_file.read_text()).group();t=a.private_root/a.phase/s['id'];e=a.evidence;e.mkdir(parents=True);host=R.Host(t/'baseline',e/'workspace',t/'PUBLIC.py',t/'HIDDEN.py',t/'REGRESSION.py');tools=host.tools();hist=[{'role':'system','content':(N3/'SYSTEM-PROMPT.txt').read_text()},{'role':'user','content':(t/'PUBLIC-TASK.txt').read_text()+f'\nInitial source revision: {host.revision}\n'}];cfg=f['config'];lim=cfg['limits'];m={'generation_requests':0,'input_token_calls':0,'tool_calls':0,'accepted_edits':0,'failed_edits':0,'invalid_revision_formats':0,'genuine_stale_conflicts':0,'actual_input':0,'actual_cached':0,'actual_output':0,'actual_total':0,'first_edit_request':None};save(e/'identity.json',{**s,'started':datetime.now(timezone.utc).isoformat(),'initial_revision':host.revision,'baseline_only':True});counter=B.InputTokenCounter(cfg['counter_endpoint'],1,30);seen=set();start=time.monotonic();stop=None
 for o in range(1,lim['requests']+1):
  body={'model':cfg['model'],'reasoning':{'effort':cfg['reasoning']},'input':hist,'tools':tools,'parallel_tool_calls':False,'store':False,'stream':False,'background':False,'truncation':'disabled','include':['reasoning.encrypted_content'],'max_output_tokens':lim['output']};wire=B.canonical_bytes(body);cnt=counter.count(body,key);m['input_token_calls']=counter.external_calls;save(e/f'input-count-{o:02}.json',cnt);ad=B.request_admission(len(wire),cnt['input_tokens'],m['actual_total'],lim['output'],lim['bytes'],lim['tokens']);save(e/f'admission-{o:02}.json',ad)
  if not ad['admitted']:stop=ad['reasons'][0];break
  save(e/f'request-{o:02}.json',body);m['generation_requests']+=1;req=urllib.request.Request(cfg['responses_endpoint'],data=wire,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=lim['timeout']) as q:raw=q.read()
   (e/f'response-{o:02}.json').write_bytes(raw);r=json.loads(raw);u=usage(r)
  except urllib.error.HTTPError as x:
   raw=x.read();(e/f'provider-error-{o:02}.bin').write_bytes(raw);stop='PROVIDER_PROMPT_REJECTED' if x.code==400 and b'invalid_prompt' in raw else 'PROVIDER_HOLD';break
  except Exception as x:save(e/f'provider-error-{o:02}.json',{'type':type(x).__name__,'message':str(x)});stop='PROVIDER_HOLD';break
  for k in ['input','cached','output','total']:m['actual_'+k]+=u[k]
  save(e/f'response-accounting-{o:02}.json',{'usage':u,'request_sha256':hashlib.sha256(wire).hexdigest(),'response_sha256':hashlib.sha256(raw).hexdigest()})
  if r.get('status')=='completed':hist.extend(copy.deepcopy(r.get('output',[])))
  schemas={x['name']:x['parameters'] for x in tools}
  def gate():
   if m['tool_calls']>=lim['tools']:return 'TOOL_CAP'
   if time.monotonic()-start>=lim['wall']:return 'WALL_CAP'
  def dispatch(n,args):
   m['tool_calls']+=1;ans,term=G.dispatch_guarded(host,n,args);code=ans.get('error',{}).get('code') if isinstance(ans,dict) else None
   if code=='INVALID_REVISION_FORMAT':m['invalid_revision_formats']+=1
   if code=='STALE_REVISION':m['genuine_stale_conflicts']+=1
   if n=='edit_exact':
    if ans.get('accepted_mutation'):m['accepted_edits']+=1;m['first_edit_request']=m['first_edit_request'] or o
    else:m['failed_edits']+=1
   return ans,term
  dr=D.drain_completed_response(r,dispatch,seen,schemas,gate)
  for j,z in enumerate(dr['records']):save(e/f'tool-{o:02}-{j:02}.json',z);hist.append({'type':'function_call_output','call_id':z['call']['call_id'],'output':json.dumps(z['response'],sort_keys=True)})
  if dr['stop']:stop=dr['stop'];break
  if not dr['records']:stop='MODEL_STOP';break
 if stop is None:stop='MAX_REQUESTS'
 final=host.final();invalid=stop in ['PROVIDER_HOLD','HOST_ADAPTER_EXCEPTION_HOLD'];save(e/'summary.json',{**s,'phase':a.phase,'stop':stop,'invalid':invalid,'metrics':m,'final':final,'initial_revision':R.revision(t/'baseline'),'final_revision':host.revision,'wall_seconds':time.monotonic()-start});print(json.dumps({'id':s['id'],'regime':s['regime'],'stop':stop,'final_correct':final['final_correct']}))
