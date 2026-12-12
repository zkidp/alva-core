from __future__ import annotations
import hashlib,json,py_compile,shutil,subprocess,sys
from pathlib import Path

def revision(root):
 h=hashlib.sha256()
 for p in sorted(Path(root).glob('*.py')):h.update(p.name.encode()+b'\0'+p.read_bytes()+b'\0')
 return h.hexdigest()
def run(script,root):
 p=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True,timeout=30)
 try:return json.loads(p.stdout)
 except Exception:return {'status':'ERROR','returncode':p.returncode,'stdout':p.stdout[-500:],'stderr':p.stderr[-500:]}
class Host:
 def __init__(self,baseline,work,public,hidden,regression):
  self.root=Path(work);shutil.copytree(baseline,work);self.public=Path(public);self.hidden=Path(hidden);self.regression=Path(regression)
 @property
 def revision(self):return revision(self.root)
 def tools(self):
  o={'type':'object','additionalProperties':False};s={'type':'string'}
  def t(n,d,p,r):return {'type':'function','name':n,'description':d,'parameters':{**o,'properties':p,'required':r},'strict':True}
  return [t('revision','Current source revision',{},[]),t('read','Read inclusive source lines',{'revision':s,'path':s,'start_line':{'type':'integer'},'end_line':{'type':'integer'}},['revision','path','start_line','end_line']),t('search','Search all Python source',{'revision':s,'text':s},['revision','text']),t('edit_exact','Replace one exact source occurrence',{'revision':s,'path':s,'old':s,'new':s},['revision','path','old','new']),t('check','Run syntax and import check',{'revision':s},['revision']),t('test','Run public task verifier',{'revision':s},['revision']),t('finish','Finish the task',{'revision':s},['revision'])]
 def dispatch(self,n,a):
  if n=='revision':return {'ok':True,'revision':self.revision}
  if a.get('revision')!=self.revision:return {'ok':False,'error':{'code':'STALE_REVISION','current_revision':self.revision}}
  if n=='read':
   p=(self.root/a['path']).resolve()
   if p.parent!=self.root.resolve() or p.suffix!='.py' or not p.is_file():return {'ok':False,'error':{'code':'INVALID_PATH'}}
   ls=p.read_text().splitlines();start=a['start_line'];end=a['end_line']
   if start<1 or end<start or start>len(ls):return {'ok':False,'error':{'code':'INVALID_READ_RANGE','valid_range':[1,len(ls)]}}
   end=min(end,len(ls));return {'ok':True,'content':'\n'.join(ls[start-1:end]),'actual_range':[start,end],'eof':end==len(ls),'next_line':None if end==len(ls) else end+1}
  if n=='search':return {'ok':True,'matches':[{'path':p.name,'line':i,'text':line} for p in sorted(self.root.glob('*.py')) for i,line in enumerate(p.read_text().splitlines(),1) if a['text'] in line]}
  if n=='edit_exact':
   p=(self.root/a['path']).resolve()
   if p.parent!=self.root.resolve() or p.suffix!='.py' or not p.is_file():return {'ok':False,'accepted_mutation':False,'error':{'code':'INVALID_PATH'}}
   text=p.read_text();count=text.count(a['old'])
   if not a['old'] or count!=1:return {'ok':False,'accepted_mutation':False,'error':{'code':'EXACT_MATCH_COUNT','count':count}}
   p.write_text(text.replace(a['old'],a['new'],1),newline='\n');return {'ok':True,'accepted_mutation':True,'revision':self.revision,'automatic_check':self._check()}
  if n=='check':return {'ok':True,'revision':self.revision,'result':self._check()}
  if n=='test':return {'ok':True,'revision':self.revision,'result':{'public':run(self.public,self.root)}}
  if n=='finish':return {'ok':True,'revision':self.revision}
  return {'ok':False,'error':{'code':'UNKNOWN_TOOL'}}
 def _check(self):
  errors=[]
  for p in sorted(self.root.glob('*.py')):
   try:py_compile.compile(str(p),doraise=True)
   except Exception as e:errors.append({'path':p.name,'message':str(e)[:500]})
  if not errors:
   code=';'.join('import '+p.stem for p in sorted(self.root.glob('*.py')))
   q=subprocess.run([sys.executable,'-c',code],cwd=self.root,capture_output=True,text=True,timeout=30)
   if q.returncode:errors.append({'path':'<imports>','message':q.stderr[-500:]})
  return {'status':'PASS' if not errors else 'FAIL','errors':errors}
 def final(self):
  c=self._check();p=run(self.public,self.root);h=run(self.hidden,self.root);r=run(self.regression,self.root)
  return {'check':c,'public':p,'hidden':h,'regression':r,'final_correct':all(x.get('status')=='PASS' for x in [c,p,h,r])}
