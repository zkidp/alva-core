#!/usr/bin/env python3
"""V2 construction-only generator with frozen deterministic universe derivation."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

R2_SHA256 = "9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa"
PRE_ENTROPY_FREEZE04_SHA256 = "b7a0ba622ffb608c06a41cf86c7887ad315a63a435bce63b12c3f155cadd84a7"
COMMON_SUBSTRATE_FREEZE_SHA256 = "f3a76f61a6b24b3ef510deca30808d63c7dbe27112a5bce32b55d718834a16c2"
DETERMINISTIC_DOMAIN = "ALVA-V2-DETERMINISTIC-UNIVERSE-V1"
STUDY_IDS = ("SS1-V2", "SS2-V2", "SS3-V2")

def sha(text: str) -> str: return hashlib.sha256(text.encode()).hexdigest()
def derive(seed: str, label: str, low: int = 2, width: int = 37) -> int:
    return low + int(sha(seed + "\n" + label)[:16], 16) % width

def candidate_seed(study: str, stratum: int, index: int) -> tuple[str,str]:
    if study not in STUDY_IDS or not isinstance(stratum, int) or not 1 <= stratum <= 8 or not isinstance(index, int) or not 0 <= index <= 999999:
        raise SystemExit("HOLD_V2_DETERMINISTIC_SEED_INPUT_INVALID")
    study_seed=sha(
        DETERMINISTIC_DOMAIN+"\n"+R2_SHA256+"\n"+PRE_ENTROPY_FREEZE04_SHA256+"\n"+
        COMMON_SUBSTRATE_FREEZE_SHA256+"\n"+study
    )
    return study_seed,sha(study_seed+"\n"+str(stratum)+"\n"+f"{index:06d}")

def module(name: str, exports: list[str], functions: list[str], deps: list[str]=[], cap=False) -> str:
    lines=['(module',f'  (name "{name}")','  (version "0.1.0")']+[f'  (dep "{d}" "0.1.0")' for d in deps]
    if cap: lines.append('  (cap io)')
    lines.append('  (export '+" ".join(exports)+')');lines += ['  '+f.replace('\n','\n  ') for f in functions]
    return '\n'.join(lines)+'\n)\n'

def fn(name: str, params: list[str], body: str, *, effect=False, pre: str|None=None) -> str:
    ps=' '.join(f'(param {p} (prim i64))' for p in params);parts=[f'(fn {name} (params {ps}) (returns (prim i64))','  (eff io)' if effect else '  (pure)']
    if pre: parts.append(f'  (pre {pre})')
    parts.append(f'  (body {body}))');return '\n'.join(parts)

def write_project(root: Path, modules: dict[str,str]) -> None:
    (root/'src').mkdir(parents=True);entries=[]
    for name,text in modules.items():
        file=name.split('.')[-1]+'.alva';(root/'src'/file).write_text(text,encoding='utf-8',newline='\n');entries.append(f'"{name}" = "src/{file}"')
    (root/'alva.toml').write_text('[project]\nname = "demo"\n\n[modules]\n'+'\n'.join(entries)+'\n',encoding='utf-8',newline='\n')

def sequential_family(study: str, stratum: int, target: int, reference: bool) -> tuple[dict[str,str],dict]:
    inc=target if reference else target-1
    effect=reference and ((study=='SS1-V2' and stratum in (7,8)) or (study=='SS2-V2' and stratum in (1,8)))
    renamed=reference and ((study=='SS1-V2' and stratum in (4,5,8)) or (study=='SS2-V2' and stratum in (3,5,8)));compute='evolve' if renamed else 'compute'
    signature=reference and ((study=='SS1-V2' and stratum in (3,6,8)) or (study=='SS2-V2' and stratum in (2,7,8)))
    params=['x','step'] if signature else ['x']
    if signature:body='(+ (ref x) (ref step))'
    elif stratum==2 and study=='SS1-V2':body=f'(+ (+ (ref x) (int {inc})) (int 0))' if reference else f'(- (ref x) (int {inc}))'
    else:body=f'(+ (ref x) (int {inc}))'
    pre='(>= (ref x) (int 0))' if reference else '(>= (ref x) (int -1))'
    logic_fns=[fn(compute,params,body,effect=effect,pre=pre)]
    has_dependent=stratum in (3,6,7) or (study=='SS2-V2' and stratum in (1,2,4,6,7,8))
    if has_dependent:
        call=f'(call {compute} (ref x)'+(f' (int {inc})' if signature else '')+')';logic_fns.append(fn('dependent',['x'],call,effect=effect))
        # Signature/caller and state-invariant families have two actual dependent call sites.
        if stratum==6 or (study=='SS2-V2' and stratum in (6,7)):
            logic_fns.append(fn('dependent_secondary',['x'],call,effect=effect))
    if study=='SS2-V2' and stratum==6:
        invariant='(post (>= (+ (field (ref result) "balance") (field (ref result) "reserve")) (int 0)))'
        state_type='(type State (record (field balance (prim i64)) (field reserve (prim i64))))'
        make_state=f'''(fn make_state (params (param balance (prim i64)) (param reserve (prim i64)))
  (returns State) (pure)
  {invariant}
  (body (record State (balance (ref balance)) (reserve (ref reserve)))))'''
        rebalance=f'''(fn rebalance (params (param s State)) (returns State) (pure)
  {invariant}
  (body (record State (balance (field (ref s) "balance")) (reserve (field (ref s) "reserve")))))'''
        total='''(fn state_total (params (param s State)) (returns (prim i64)) (pure)
  (body (+ (field (ref s) "balance") (field (ref s) "reserve"))))'''
        compute_state=fn('compute',['x'],f'(call state_total (call rebalance (call make_state (ref x) (int {inc}))))',pre=pre)
        logic_fns=[state_type,make_state,rebalance,total,compute_state]
        compute='compute';has_dependent=False
    exports=[compute]+(['dependent'] if has_dependent else [])+(['dependent_secondary'] if len(logic_fns)>2 else [])
    if study=='SS2-V2' and stratum==6:exports=['State','make_state','rebalance','state_total','compute']
    logic=module('demo.logic',exports,logic_fns,cap=effect)
    cross=stratum in (4,5,8) or (study=='SS2-V2' and stratum in (3,5,8));app_target='demo.logic.dependent' if has_dependent else f'demo.logic.{compute}'
    args='(int 0)'+(f' (int {inc})' if signature and not has_dependent else '');app=module('demo.app',['run'],[fn('run',[],f'(call {app_target} {args})',effect=effect)],deps=['demo.logic'],cap=effect)
    modules={'demo.logic':logic,'demo.app':app};nodes=[f'demo.logic.{compute}','demo.app.run'];edges=[]
    if cross:
        bridge_call=f'(call demo.logic.{compute} (ref x)'+(f' (int {inc})' if signature else '')+')'
        modules['demo.bridge']=module('demo.bridge',['forward'],[fn('forward',['x'],bridge_call,effect=effect)],deps=['demo.logic'],cap=effect)
        modules['demo.app']=module('demo.app',['run'],[fn('run',[],f'(call demo.bridge.forward (int 0))',effect=effect)],deps=['demo.bridge'],cap=effect)
        nodes.append('demo.bridge.forward');edges=[['demo.app.run','demo.bridge.forward'],['demo.bridge.forward',f'demo.logic.{compute}']]
    else: edges=[['demo.app.run',app_target]]
    labels={1:'literal_change',2:'operator_repair',3:'same_module_signature_coordination',4:'cross_module_contract_coordination',5:'rename_with_dependents',6:'signature_with_callers',7:'effect_or_contract_propagation',8:'mixed_rename_signature_effect'}
    behavior_source=f'demo.logic.{compute}' if not signature else ('demo.logic.dependent' if has_dependent else ('demo.bridge.forward' if cross else 'demo.app.run'))
    behavior_sources=[f'demo.logic.{compute}'] if not signature else [f'demo.logic.{compute}',behavior_source]
    return modules,{'entry_function':f'demo.logic.{compute}','behavior_source':behavior_source,'behavior_sources':behavior_sources,'expected_increment':inc,'structural_required':{'function':f'demo.logic.{compute}','arity':len(params),'effect':'io' if effect else 'pure','pre_literal':0},
      'graph_motif':{'nodes':nodes,'edges':edges,'changed_node':f'demo.logic.{compute}','mechanically_impacted_nodes':nodes},
      'family_contract':{'operation_family':labels[stratum],
        'implemented_operations':({1:['replace_literal'],2:['replace_operator'],3:['change_signature','update_callers'],4:['change_export','update_dependents'],5:['rename_entity'],6:['change_signature','update_callers'],7:['change_contract','update_dependents'],8:['rename_entity','change_signature','update_callers']} if study=='SS1-V2' else {1:['change_effect','update_callers'],2:['change_signature','update_callers'],3:['change_export','update_dependents'],4:['change_contract','update_dependents'],5:['rename_entity','update_dependents'],6:['change_invariant','update_dependents'],7:['change_signature','update_callers'],8:['change_effect','change_signature','rename_entity']})[stratum],
        'module_count':len(modules),'definition':f'demo.logic.{compute}','signature_arity':len(params),'effect':'io' if effect else 'pure','cross_module':cross}}

def ss3_project(left:int,right:int,name='compute',arity=1,effect=False,pre='(>= (ref x) (int 0))')->dict[str,str]:
    params=['x']+(['bias'] if arity==2 else []);expr=f'(+ (+ (ref x) (int {left})) (int {right}))' if arity==1 else f'(+ (+ (ref x) (ref bias)) (int {right}))'
    logic=module('demo.logic',[name],[fn(name,params,expr,effect=effect,pre=pre)],cap=effect);args='(int 0)'+(f' (int {left})' if arity==2 else '')
    app=module('demo.app',['run'],[fn('run',[],f'(call demo.logic.{name} {args})',effect=effect)],deps=['demo.logic'],cap=effect);return {'demo.logic':logic,'demo.app':app}

def ss3_record_project(left:int,right:int)->dict[str,str]:
    pair='(type Pair (record (field left (prim i64)) (field right (prim i64))))'
    make='''(fn make_pair (params (param left (prim i64)) (param right (prim i64))) (returns Pair) (pure)
  (body (record Pair (left (ref left)) (right (ref right)))))'''
    total='''(fn pair_total (params (param p Pair)) (returns (prim i64)) (pure)
  (body (+ (field (ref p) "left") (field (ref p) "right"))))'''
    compute=fn('compute',['x'],f'(call pair_total (call make_pair (+ (ref x) (int {left})) (int {right})))',pre='(>= (ref x) (int 0))')
    logic=module('demo.logic',['Pair','make_pair','pair_total','compute'],[pair,make,total,compute]);app=module('demo.app',['run'],[fn('run',[], '(call demo.logic.compute (int 0))')],deps=['demo.logic'])
    return {'demo.logic':logic,'demo.app':app}

def ss3_independent_function_project(left:int,right:int)->dict[str,str]:
    left_fn=fn('left_part',['x'],f'(+ (ref x) (int {left}))');right_fn=fn('right_part',[],f'(int {right})')
    compute=fn('compute',['x'],'(+ (call left_part (ref x)) (call right_part))',pre='(>= (ref x) (int 0))')
    logic=module('demo.logic',['left_part','right_part','compute'],[left_fn,right_fn,compute]);app=module('demo.app',['run'],[fn('run',[],'(call demo.logic.compute (int 0))')],deps=['demo.logic'])
    return {'demo.logic':logic,'demo.app':app}

def ss3_dependency_project(left:int,right:int)->dict[str,str]:
    base=fn('base_part',['x'],f'(+ (ref x) (int {left}))');dependent=fn('dependent_part',['x'],'(call base_part (ref x))');offset=fn('offset',[],f'(int {right})')
    compute=fn('compute',['x'],'(+ (call dependent_part (ref x)) (call offset))',pre='(>= (ref x) (int 0))')
    logic=module('demo.logic',['base_part','dependent_part','offset','compute'],[base,dependent,offset,compute]);app=module('demo.app',['run'],[fn('run',[],'(call demo.logic.compute (int 0))')],deps=['demo.logic'])
    return {'demo.logic':logic,'demo.app':app}

def build_ss3(root:Path,stratum:int,target:int)->dict:
    conflict=stratum>=5;p=(2,3)
    if conflict:
        t1=(target,3);t2=(target+1,3);states={'P0':p,'T1':t1,'T2':t2,'T1_T2':t2,'T2_T1':t1,'Tstar':(target+2,3),'reference':(target+2,3)}
    else:
        t1=(target,3);t2=(2,target+1);both=(target,target+1);states={'P0':p,'T1':t1,'T2':t2,'T1_T2':both,'T2_T1':both,'Tstar':both,'reference':both}
    for label,(left,right) in states.items():
        name='evolve' if stratum==6 and label in ('T1','T1_T2','Tstar','reference') else 'compute';arity=2 if stratum==7 and label in ('T1','T1_T2','Tstar','reference') else 1
        effect=stratum==8 and label in ('T2','T1_T2','Tstar','reference');pre='(>= (ref x) (int 0))' if stratum!=8 or label in ('T1','T1_T2','Tstar','reference') else '(>= (ref x) (int -1))'
        if stratum==1:project=ss3_record_project(left,right)
        elif stratum==2:project=ss3_independent_function_project(left,right)
        elif stratum==3:project=ss3_dependency_project(left,right)
        else:project=ss3_project(left,right,name,arity,effect,pre)
        write_project(root/label,project)
    entry='demo.logic.'+('evolve' if stratum==6 else 'compute')
    sources=['demo.logic.left_part','demo.logic.right_part'] if stratum==2 else (['demo.logic.base_part','demo.logic.offset'] if stratum==3 else ([entry,'demo.app.run'] if stratum==7 else [entry]))
    return {'entry_function':entry,'behavior_source':sources[0],'behavior_sources':sources,'expected_increment':sum(states['reference']),'structural_required':{'function':entry,'arity':2 if stratum==7 else 1,'pre_literal':0},
      'algebra':{'P0':list(p),'T1':list(states['T1']),'T2':list(states['T2']),'T1_then_T2':list(states['T1_T2']),'T2_then_T1':list(states['T2_T1']),'Tstar':list(states['Tstar']),'I1':'T1 intention','I2':'T2 intention','conflict_truth':'CONFLICTS' if conflict else 'COMMUTES'},
      'family_contract':{'operation_family':'two_writer_semantic_algebra','conflict_truth':'CONFLICTS' if conflict else 'COMMUTES','materialized_states':['P0','T1','T2','T1_T2','T2_T1','Tstar']}}

def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=('toy','candidate'),required=True);p.add_argument('--toy-seed');p.add_argument('--templates',type=Path,required=True);p.add_argument('--study',required=True);p.add_argument('--stratum',type=int,required=True);p.add_argument('--index',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.mode=='toy':
        if not a.toy_seed or not a.toy_seed.startswith('PERMANENTLY-EXCLUDED-TOY-'): raise SystemExit('HOLD_V2_TOY_MODE_INPUT_INVALID')
        seed=a.toy_seed;study_seed=None
    else:
        if a.toy_seed: raise SystemExit('HOLD_V2_RESEARCHER_SEED_FORBIDDEN')
        study_seed,seed=candidate_seed(a.study,a.stratum,a.index)
    rows=json.loads(a.templates.read_text(encoding='utf-8'))['families'];matches=[x for x in rows if x['study']==a.study and x['stratum']==a.stratum]
    if len(matches)!=1: raise SystemExit('HOLD_V2_TEMPLATE_BINDING_INVALID')
    family=matches[0];target=derive(seed,'target',4,31)
    if a.study=='SS3-V2':details=build_ss3(a.output,a.stratum,target)
    else:
        p0,_=sequential_family(a.study,a.stratum,target,False);ref,details=sequential_family(a.study,a.stratum,target,True);write_project(a.output/'P0',p0);write_project(a.output/'reference',ref)
    transform={'schema_version':'alva-v2-declarative-transform-v2','study':a.study,'stratum':a.stratum,'index':a.index,'family':family['family'],'motif':family['motif'],'toy_permanently_excluded':a.mode=='toy','candidate_seed_sha256':seed if a.mode=='candidate' else None,'study_seed_sha256':study_seed,'target':target,**details,'obligations':['project_check_passes','family_structural_contract_holds','independent_behavioral_or_algebra_oracle_holds']}
    (a.output/'TRANSFORMATION.json').write_text(json.dumps(transform,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':'BUILT','toy':a.mode=='toy','family':family['family']}));return 0
if __name__=='__main__':raise SystemExit(main())
