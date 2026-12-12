"""Fresh, outcome-independent CHANGE_SIGNATURE calibration generator."""
from __future__ import annotations
import hashlib,json,shutil
from pathlib import Path
REGIMES={'S4':{'affected_sites':14,'modules':6,'caller_paths':4,'typed_hole_positions':3},'S5':{'affected_sites':19,'modules':8,'caller_paths':5,'typed_hole_positions':4},'S6':{'affected_sites':26,'modules':10,'caller_paths':7,'typed_hole_positions':5}}
STAGE_A_LABELS={'S4':['ledger','catalog','shipment','identity'],'S5':['forecast','warehouse','invoice','workflow'],'S6':['telemetry','entitlement','settlement','scheduler']}
STAGE_B_LABELS=['allocation','compliance','inventory','dispatch','retention','exchange','portfolio','provisioning']
def write(p,s):Path(p).write_text(s,encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tree_sha(root):
 h=hashlib.sha256()
 for p in sorted(Path(root).glob('*.py')):h.update(p.name.encode()+b'\0'+p.read_bytes()+b'\0')
 return h.hexdigest()
def sources(cfg,label,reference=False):
 sites=cfg['affected_sites']-1;modules=cfg['modules'];params=', currency: str' if reference else '';call=', currency' if reference else ''
 files={'unrelated.py':"def quote(amount: int) -> str:\n    return 'legacy:' + str(amount)\n",'domain.py':f"def quote(amount: int{params}) -> str:\n    return str(amount)"+(" + ':' + currency.lower()" if reference else "")+"\n"};mechanical=[{'path':'domain.py','entity':'domain.quote','relation':'signature'}]
 for m in range(1,modules):
  ids=[i for i in range(sites) if i%(modules-1)==m-1];body="from domain import quote\n\n"
  for i in ids:
   body+=f"def branch_{i}(amount: int{params}) -> str:\n    return quote(amount{call})\n\n";mechanical.append({'path':f'branch{m}.py','entity':f'branch{m}.branch_{i}','relation':'signature_and_call_arity'})
  files[f'branch{m}.py']=body
 imports='\n'.join(f"from branch{m} import "+', '.join(f'branch_{i}' for i in range(sites) if i%(modules-1)==m-1) for m in range(1,modules))
 files['api.py']=imports+f"\n\ndef run_all(amount: int{params}) -> list[str]:\n    return ["+', '.join(f'branch_{i}(amount{call})' for i in range(sites))+"]\n";mechanical.append({'path':'api.py','entity':'api.run_all','relation':'signature_and_call_arity'})
 task=f"Evolve domain.quote to require a currency string and return '<amount>:<lowercase currency>'. Propagate the caller-provided currency through every branch and api.run_all. Each function must accept its own currency argument and forward that exact public value. Leave unrelated.quote unchanged. Program family: {label}."
 return files,task,mechanical
def verifier(cfg,label,hidden=False):
 n=cfg['affected_sites']-1;amount=17 if hidden else 5;currency='AUD' if hidden else 'USD';expected=f'{amount}:{currency.lower()}'
 return f"""import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\nchecks=[]\ndef c(i,x):checks.append({{'id':i,'status':'PASS' if x else 'FAIL'}})\ntry:\n import api,unrelated\n c('P1',api.run_all({amount},{currency!r})==[{expected!r}]*{n})\n c('P2',unrelated.quote(3)=='legacy:3')\nexcept Exception:c('EXCEPTION',False)\nprint(json.dumps({{'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','checks':checks}},sort_keys=True))\n"""
def regression():return """import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\ntry:\n import unrelated\n ok=unrelated.quote(9)=='legacy:9'\nexcept Exception:ok=False\nprint(json.dumps({'status':'PASS' if ok else 'FAIL','checks':[{'id':'R1','status':'PASS' if ok else 'FAIL'}]},sort_keys=True))\n"""
def build_task(root,regime,index,phase):
 cfg=REGIMES[regime];label=(STAGE_A_LABELS[regime] if phase=='A' else STAGE_B_LABELS)[index];tid=f'N3-{phase}-{regime}-{index+1:02}';t=Path(root)/tid;(t/'baseline').mkdir(parents=True);(t/'reference').mkdir();base,task,mechanical=sources(cfg,label,False);ref,_,_=sources(cfg,label,True)
 for n,x in base.items():write(t/'baseline'/n,x)
 for n,x in ref.items():write(t/'reference'/n,x)
 write(t/'PUBLIC-TASK.txt',task+'\n');write(t/'PUBLIC.py',verifier(cfg,label,False));write(t/'HIDDEN.py',verifier(cfg,label,True));write(t/'REGRESSION.py',regression())
 return {'id':tid,'phase':phase,'regime':regime,'task_index':index+1,'program_change_family':label,'parameters':cfg,'operator_opportunity_count':cfg['affected_sites'],'typed_holes_operator_would_create':cfg['typed_hole_positions'],'mechanical_sites':mechanical,'initial_tree_sha256':tree_sha(t/'baseline'),'reference_tree_sha256':tree_sha(t/'reference'),'task_sha256':sha(t/'PUBLIC-TASK.txt'),'public_sha256':sha(t/'PUBLIC.py'),'hidden_sha256':sha(t/'HIDDEN.py'),'regression_sha256':sha(t/'REGRESSION.py')}
def build_a(root):
 root=Path(root);shutil.rmtree(root,ignore_errors=True);root.mkdir(parents=True);return [build_task(root,r,i,'A') for r in REGIMES for i in range(4)]
def build_b(root,regime):
 root=Path(root);root.mkdir(parents=True,exist_ok=True);return [build_task(root,regime,i,'B') for i in range(8)]
