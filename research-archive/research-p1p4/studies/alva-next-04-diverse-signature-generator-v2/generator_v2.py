"""Seeded structurally diverse signature-evolution package generator, version 2."""
from __future__ import annotations
import hashlib,json,random,shutil
from pathlib import Path
VERSION='SIGNATURE_GENERATOR_V2.1'
ARCHETYPES=['STAR_FANOUT','LAYERED_PROPAGATION','BRANCHED_DAG','DIAMOND_PROPAGATION','MULTI_MODULE_FANOUT','ALIAS_REEXPORT_PATH']
REGIMES={'V2-S5':{'affected_sites':(20,24),'modules':(8,10),'caller_paths':(5,7),'typed_hole_positions':(4,5)},'V2-S6':{'affected_sites':(24,30),'modules':(9,12),'caller_paths':(6,9),'typed_hole_positions':(5,6)},'V2-S7':{'affected_sites':(30,36),'modules':(11,14),'caller_paths':(8,11),'typed_hole_positions':(6,8)}}
CONTRACTS=[
 ('currency','str','lower','USD','TrY','currency formatting'),('tenant','str','upper','acme','north','tenant tagging'),('region','str','lower','EU-WEST','AP-SOUTH','region routing'),('locale','str','upper','en-au','fr-ca','locale labeling'),('priority','int','add',3,-2,'priority adjustment'),('unit','int','multiply',4,0,'unit scaling'),('enabled','bool','boolword',True,False,'feature state'),('mode','str','reverse','safe','rapid','mode encoding'),('version','int','suffix',7,0,'version suffix'),('namespace','str','prefix','alpha','zeta','namespace prefix'),('tier','int','subtract',2,-3,'tier adjustment'),('channel','str','length','mobile','x','channel length')]
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
def write(p,s):Path(p).write_text(s,encoding='utf-8',newline='\n')
def tree_sha(files):return digest({k:files[k] for k in sorted(files)})
def value_repr(v):return repr(v)
def expr(op):
 return {'lower':"str(amount) + ':' + context.lower()",'upper':"context.upper() + ':' + str(amount)",'add':"str(amount + context)",'multiply':"str(amount * context)",'boolword':"('on' if context else 'off') + ':' + str(amount)",'reverse':"context[::-1] + ':' + str(amount)",'suffix':"str(amount) + ':v' + str(context)",'prefix':"context + '/' + str(amount)",'subtract':"str(amount - context)",'length':"str(amount) + ':' + str(len(context))"}[op]
def expected(op,amount,ctx):
 if op=='lower':return f'{amount}:{str(ctx).lower()}'
 if op=='upper':return f'{str(ctx).upper()}:{amount}'
 if op=='add':return str(amount+ctx)
 if op=='multiply':return str(amount*ctx)
 if op=='boolword':return ('on' if ctx else 'off')+f':{amount}'
 if op=='reverse':return str(ctx)[::-1]+f':{amount}'
 if op=='suffix':return f'{amount}:v{ctx}'
 if op=='prefix':return f'{ctx}/{amount}'
 if op=='subtract':return str(amount-ctx)
 return f'{amount}:{len(str(ctx))}'
def topology(seed,regime,params=None):
 r=random.Random(f'{VERSION}:{seed}:{regime}');bounds=REGIMES[regime];affected=r.randint(*bounds['affected_sites']);modules=r.randint(*bounds['modules']);paths=r.randint(*bounds['caller_paths']);holes=r.randint(*bounds['typed_hole_positions']);n=affected-2;arch=ARCHETYPES[seed%len(ARCHETYPES)];data_modules=modules-3;parents=[]
 for i in range(n):
  if arch in ('STAR_FANOUT','MULTI_MODULE_FANOUT','ALIAS_REEXPORT_PATH'):p=-1
  elif arch=='LAYERED_PROPAGATION':p=i-1
  elif arch=='BRANCHED_DAG':p=-1 if i<paths else r.randrange(max(1,i//2),i)
  else:p=-1 if i<2 else max(-1,(i//2)-1)
  parents.append(p)
 module_of=[min(data_modules-1,(i*data_modules)//max(1,n)) for i in range(n)];roots=[i for i in range(n) if i not in parents]
 return {'archetype':arch,'affected_sites':affected,'modules':modules,'caller_paths':paths,'typed_hole_positions':holes,'nodes':n,'parents':parents,'module_of':module_of,'roots':roots,'alias_reexport':arch=='ALIAS_REEXPORT_PATH'}
def generate(seed,regime,family_parameters=None):
 top=topology(seed,regime,family_parameters);name,typ,op,pub,hid,relation=CONTRACTS[seed%len(CONTRACTS)];r=random.Random(seed*104729+17);amount=5+r.randrange(5);hidden_amount=17+r.randrange(11);default={'str':"''",'int':'0','bool':'False'}[typ];ann={'str':'str','int':'int','bool':'bool'}[typ];files={};files['core.py']=f"def render(amount: int"+(f", context: {ann}" if family_parameters=='reference' else '')+") -> str:\n    return "+(expr(op) if family_parameters=='reference' else "str(amount)")+"\n";imports={i:set() for i in range(max(top['module_of'])+1)};defs={i:[] for i in imports}
 for i,p in enumerate(top['parents']):
  mod=top['module_of'][i];callee=('public_render' if top['alias_reexport'] else 'render') if p==-1 else f'step_{p}';callee_mod=('gateway' if top['alias_reexport'] else 'core') if p==-1 else f'm{top["module_of"][p]}'
  if callee_mod!=f'm{mod}':imports[mod].add((callee_mod,callee))
  param=f", context: {ann}" if family_parameters=='reference' else '';arg=', context' if family_parameters=='reference' else ''
  defs[mod].append(f"def step_{i}(amount: int{param}) -> str:\n    return {callee}(amount{arg})\n")
 for mod in defs:
  imp=''.join(f'from {m} import {n}\n' for m,n in sorted(imports[mod]));files[f'm{mod}.py']=imp+('\n' if imp else '')+'\n'.join(defs[mod])
 if top['alias_reexport']:files['gateway.py']='from core import render as public_render\n'
 api_imports=[]
 for i in top['roots']:api_imports.append(f'from m{top["module_of"][i]} import step_{i}')
 param=f", context: {ann}" if family_parameters=='reference' else '';arg=', context' if family_parameters=='reference' else '';files['api.py']='\n'.join(api_imports)+f"\n\ndef run_all(amount: int{param}) -> list[str]:\n    return ["+', '.join(f'step_{i}(amount{arg})' for i in top['roots'])+"]\n";guard=1000+seed;files['unrelated.py']=f"def stable_guard(value: int) -> int:\n    return value + {guard}\n"
 contract={'parameter_type':typ,'evolution':'add_required_public_parameter','propagation_obligations':top['affected_sites'],'typed_hole_positions':top['typed_hole_positions'],'semantic_relation':op,'preservation':'stable_guard'};behavior={'output_relation':op,'public_edge_family':f'{typ}:{pub!r}','hidden_edge_family':f'{typ}:{hid!r}','regression_family':f'additive_guard_mod_{seed%11}'};normtop={'archetype':top['archetype'],'nodes':top['nodes'],'modules':top['modules'],'parents':top['parents'],'module_of':top['module_of'],'roots':top['roots'],'depth_profile':depths(top['parents']),'degree_profile':degrees(top['parents']),'alias_reexport':top['alias_reexport']};fps={'program_topology':digest(normtop),'change_contract':digest(contract),'behavioral_contract':digest(behavior)};fps['combined_family']=digest(fps)
 task=f"Evolve the public rendering API by adding required parameter `{name}: {ann}`. Propagate the caller-provided value through every generated step and `api.run_all`; `core.render` must implement this public relation: {relation}. Preserve `unrelated.stable_guard`.\n"
 public=verifier(amount,pub,expected(op,amount,pub),top['roots'],guard);hidden=verifier(hidden_amount,hid,expected(op,hidden_amount,hid),top['roots'],guard);reg=regression(guard)
 return {'seed':seed,'regime':regime,'version':VERSION,'topology':top,'contract':contract,'behavior':behavior,'fingerprints':fps,'files':files,'task':task,'public':public,'hidden':hidden,'regression':reg,'initial_tree_sha256':tree_sha(files)}
def depths(parents):
 out=[]
 for i in range(len(parents)):
  d=0;p=parents[i]
  while p>=0:d+=1;p=parents[p]
  out.append(d)
 return sorted(out)
def degrees(parents):
 deg=[0]*(len(parents)+1)
 for p in parents:deg[p+1]+=1
 return sorted(deg)
def verifier(amount,ctx,exp,roots,guard):return f"""import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\nchecks=[]\ndef c(i,x):checks.append({{'id':i,'status':'PASS' if x else 'FAIL'}})\ntry:\n import api,unrelated\n c('BEHAVIOR',api.run_all({amount},{ctx!r})==[{exp!r}]*{len(roots)})\n c('PRESERVE',unrelated.stable_guard(2)=={guard+2})\nexcept Exception:c('EXCEPTION',False)\nprint(json.dumps({{'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','checks':checks}},sort_keys=True))\n"""
def regression(guard):return f"""import json,sys\nfrom pathlib import Path\nroot=Path(sys.argv[1]);sys.path.insert(0,str(root))\ntry:\n import unrelated\n ok=unrelated.stable_guard(-3)=={guard-3}\nexcept Exception:ok=False\nprint(json.dumps({{'status':'PASS' if ok else 'FAIL','checks':[{{'id':'R','status':'PASS' if ok else 'FAIL'}}]}},sort_keys=True))\n"""
def materialize(root,pkg):
 root=Path(root);shutil.rmtree(root,ignore_errors=True);(root/'baseline').mkdir(parents=True);(root/'reference').mkdir();ref=generate(pkg['seed'],pkg['regime'],'reference')
 for n,s in pkg['files'].items():write(root/'baseline'/n,s)
 for n,s in ref['files'].items():write(root/'reference'/n,s)
 write(root/'PUBLIC-TASK.txt',pkg['task']);write(root/'PUBLIC.py',pkg['public']);write(root/'HIDDEN.py',pkg['hidden']);write(root/'REGRESSION.py',pkg['regression'])
 meta={k:v for k,v in pkg.items() if k!='files'};meta.update({'reference_tree_sha256':tree_sha(ref['files']),'task_sha256':hashlib.sha256(pkg['task'].encode()).hexdigest(),'public_sha256':hashlib.sha256(pkg['public'].encode()).hexdigest(),'hidden_sha256':hashlib.sha256(pkg['hidden'].encode()).hexdigest(),'regression_sha256':hashlib.sha256(pkg['regression'].encode()).hexdigest()});return meta
