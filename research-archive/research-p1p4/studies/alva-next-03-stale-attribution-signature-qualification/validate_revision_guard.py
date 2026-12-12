from __future__ import annotations
import importlib.util,json,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
R=load('n3_runtime',H.parent/'alva-next-01-constrained-edit-discovery'/'calibration_runtime.py');G=load('n3_guard',H/'revision_guard.py')
def main(task):
 task=Path(task);rows=[]
 with tempfile.TemporaryDirectory() as d:
  host=R.Host(task/'baseline',Path(d)/'work',task/'PUBLIC.py',task/'HIDDEN.py',task/'REGRESSION.py');r0=host.revision
  a,t=G.dispatch_guarded(host,'search',{'revision':r0[:-1],'text':'def '});rows.append({'id':'malformed_is_ordinary','pass':a['error']['code']=='INVALID_REVISION_FORMAT' and t is None and host.revision==r0})
  src=(host.root/'domain.py').read_text();a,t=G.dispatch_guarded(host,'edit_exact',{'revision':r0,'path':'domain.py','old':src,'new':src+'\n'});r1=host.revision;rows.append({'id':'valid_edit_advances','pass':a.get('accepted_mutation') and r1!=r0 and t is None})
  a,t=G.dispatch_guarded(host,'read',{'revision':r0,'path':'domain.py','start_line':1,'end_line':2});rows.append({'id':'genuine_stale_fails_closed','pass':a['error']['code']=='STALE_REVISION' and t=='STALE_CONFLICT' and host.revision==r1})
  a,t=G.dispatch_guarded(host,'read',{'revision':r1,'path':'domain.py','start_line':1,'end_line':2});rows.append({'id':'current_revision_works','pass':a.get('ok') and t is None})
 out={'schema':'alva.next-03.harness-repair-validation.v1','checks':rows,'status':'PASS' if all(x['pass'] for x in rows) else 'FAIL','generation_calls':0,'task_semantics_changed':False,'operator_semantics_changed':False};(H/'HARNESS-REPAIR-VALIDATION.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',newline='\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':import sys;main(sys.argv[1])
