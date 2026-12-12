"""Run 72 public synthetic cells; never opens an archive or provider transport."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile
import tomllib

from score_wp5 import ARMS, SIZES, score
from wp5_constructor_v2 import CellStop, Navigator, TOKEN_LIMIT, freeze


def sha(data):return hashlib.sha256(data).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def write(path,value):path.write_bytes(json.dumps(value,ensure_ascii=False,indent=2,default=str).encode()+b'\n')


def source_function(text,name):
    import re
    match=re.search(r'\bfn\s+'+re.escape(name)+r'\s*\(',text)
    if not match:raise RuntimeError('PUBLIC_REFERENCE_DECLARATION_ABSENT')
    quoted=False;escaped=False;depth=0;opened=False
    for pos in range(match.end(),len(text)):
        ch=text[pos]
        if quoted:
            if escaped:escaped=False
            elif ch=='\\':escaped=True
            elif ch=='"':quoted=False
        elif ch=='"':quoted=True
        elif ch=='{':depth+=1;opened=True
        elif ch=='}':
            depth-=1
            if opened and depth==0:return text[match.start():pos+1]
    raise RuntimeError('PUBLIC_REFERENCE_DECLARATION_INCOMPLETE')


def covered(navigation, target, original):
    if target in navigation['entities']:return True
    by_path={}
    for read in navigation['reads']:
        if 'path' in read:by_path.setdefault(read['path'],[]).append(read)
    for reads in by_path.values():
        # Merge only adjoining line windows; headers are never source evidence.
        ordered=sorted(reads,key=lambda r:r['start']); groups=[]
        for read in ordered:
            if groups and read['start']<=groups[-1][0]+len(groups[-1][1].splitlines()):
                start,text=groups[-1]; overlap=read['start']-start
                old_lines=text.splitlines(keepends=True)
                new_lines=read['code'].splitlines(keepends=True)
                groups[-1]=(start,''.join(old_lines[:overlap]+new_lines))
            else:groups.append((read['start'],read['code']))
        if any(original in text for _,text in groups):return True
    return False


def independent_arithmetic(rows, result, draw):
    from statistics import median
    x=[math.log(v) for v in SIZES.values()]; xm=sum(x)/4
    denom=sum((v-xm)**2 for v in x)
    lookup={(r['task'],r['size'],r['arm']):r for r in rows}
    actual={r['task']:r for r in result['task_rows']}
    comparisons=[]
    for cat,entry in draw.items():
        for task in entry['formal']:
            values={}
            for arm in ARMS:
                cells=[lookup[(task,size,arm)] for size in SIZES]
                if all(r['status']=='PASS' for r in cells):
                    y=[math.log(r['context_tokens']) for r in cells]; ym=sum(y)/4
                    manual=sum((a-xm)*(b-ym) for a,b in zip(x,y))/denom
                    values[arm]=manual
                    assert abs(manual-float(actual[task]['arms'][arm]['slope']))<1e-12
                    comparisons.append({'task':task,'arm':arm,'independent_float_ols':manual,
                                        'decimal_ols':str(actual[task]['arms'][arm]['slope'])})
    # Hand-computable complete 72-cell branches: N=constant, T1=size, T0=size^2
    # gives slopes 0,1,2 and medians -1/-2; changing T1 to constant yields C1.
    checks=[]
    for mode,expected in [('C2','C2'),('C1','C1'),('TIE',None)]:
        fixture=[]
        for cat,entry in draw.items():
            for task in entry['formal']:
                for arm in ARMS:
                    for size,corpus in SIZES.items():
                        exponent=0 if cat=='L' or arm=='N' else (2 if arm=='T0' else 1)
                        if mode in ('C1','TIE') and arm=='T1':exponent=0
                        if mode=='TIE' and arm=='T0':exponent=0
                        fixture.append({'task':task,'size':size,'arm':arm,'status':'PASS',
                                        'context_tokens':corpus**exponent})
        scored=score(fixture,draw,synthetic=True)
        assert scored['conclusion_ceiling']==expected
        if mode=='C2':
            assert all(abs(v+1)<1e-50 for v in scored['paired_medians'].values())
            assert all(abs(v+2)<1e-50 for v in scored['paired_medians_n_minus_t0'].values())
        checks.append({'fixture':mode,'expected_ceiling':expected,'status':scored['status'],
                       'actual_ceiling':scored['conclusion_ceiling'],
                       'n_minus_t1':scored['paired_medians'],'n_minus_t0':scored['paired_medians_n_minus_t0']})
    return {'passed':True,'real_trajectory_checks':comparisons,'hand_computable_checks':checks}


def run(args):
    if sys.platform!='linux':raise RuntimeError('LINUX_REQUIRED')
    sys.path.insert(0,str(args.core))
    from tokenizers import Tokenizer
    from integrations.benchmark_runtime_v2.sandbox import SDK
    from integrations.codex.maintenance_evaluator import LinuxProjectEvaluator
    from integrations.codex.maintenance_host import AgentProcess,project_source_loader
    from shared_pipeline import SharedHost,CompilerDrafts
    from tool_service import ToolService,schemas
    # Public authoring file; only text/category/id reach Navigator. Changes and
    # acceptance are accessed by the evaluation phase AFTER navigation freeze.
    from h5_synthetic_specs import rust_check
    specs_path = Path(__file__).with_name(
        "h5_synthetic_specs.py" if args.batch == "original" else "h5_v2_new_specs.py")
    from runpy import run_path
    TASKS = run_path(str(specs_path))["TASKS"]
    enrollment = json.loads(args.enrollment.read_bytes())
    for name, digest in enrollment["files"].items():
        if sha((args.method.parent / name).read_bytes()) != digest:
            raise RuntimeError(f"INPUT_PIN_MISMATCH:{name}")
    args.output.mkdir(parents=True,exist_ok=False)
    class PublicEvaluator(LinuxProjectEvaluator):
        def __init__(self,*a,receipt_dir,**kw):
            super().__init__(*a,**kw);self.receipt_dir=receipt_dir;self.number=0
        def __call__(self,*a,**kw):
            receipt=super().__call__(*a,**kw)
            write(self.receipt_dir/('independent-evaluator-'+str(self.number)+'.json'),receipt)
            self.number+=1
            # Evaluator retains the last 6000 characters. On S2-S4 the initial
            # "running N tests" line is outside that tail; the final summary is
            # the stable evidence that execution really reached the test binary.
            if 'test result:' not in receipt.get('test',{}).get('stdout',''):
                raise RuntimeError('PUBLIC_ACCEPTANCE_DID_NOT_EXECUTE')
            return receipt
    tokenizer=Tokenizer.from_file(str(args.tokenizer))
    count=lambda b:len(tokenizer.encode(b.decode(),add_special_tokens=False).ids)
    compiler=CompilerDrafts(args.binary)
    sdk=SDK(args.binary,args.toolchain,args.registry)
    rows=[]; baselines={}; hold=None
    draw={cat:{'formal':[t['id'] for t in TASKS if t['category']==cat]} for cat in ('L','X','D')}
    write(args.output/'public-tasks.json',TASKS)
    pins={'method_sha256':sha(args.method.read_bytes()),'binary_sha256':sha(args.binary.read_bytes()),
          'tokenizer_sha256':sha(args.tokenizer.read_bytes()),'synthetic_specs_sha256':sha(specs_path.read_bytes()),
          'constructor_sha256':sha(Path(__file__).with_name('wp5_constructor_v2.py').read_bytes()),
          'driver_sha256':sha(Path(__file__).read_bytes()),'scorer_sha256':sha(Path(__file__).with_name('score_wp5.py').read_bytes()),
          'source_sizes':SIZES,'batch':args.batch,'token_limit':TOKEN_LIMIT,
          'enrollment_sha256':sha(args.enrollment.read_bytes()),'model_api_calls':0,'synthetic_only':True,
          'h3_binding_sha256':sha((args.prompts.parents[1]/'H3-PROMPTS.json').read_bytes())}
    write(args.output/'input-pins.json',pins)
    for task in TASKS:
        for size in SIZES:
            source=args.corpus/size/'alva.toml'; files=project_source_loader(source)()
            manifest=tomllib.loads(files['alva.toml'].decode())
            # Trusted guard setup only; Navigator never receives this list.
            policy={'component_modules':[m for m in manifest['modules'] if m.startswith(('build.','store.'))]}
            for arm in ARMS:
                key=f"{task['id']}-{size}-{arm}"; folder=args.output/key; folder.mkdir()
                row={'task':task['id'],'category':task['category'],'size':size,'arm':arm,'status':'NOT_RUN',
                     'synthetic_only':True}
                if hold:
                    row['reason']='PRIOR_INFRASTRUCTURE_HOLD';rows.append(row);write(folder/'result.json',row);continue
                try:
                    with tempfile.TemporaryDirectory(prefix='scale01-h5-cell-') as temp:
                        root=Path(temp)
                        for name,data in files.items():
                            p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
                        host=SharedHost(lambda:AgentProcess(args.binary),root/'alva.toml',policy,
                                        project_source_loader(root/'alva.toml'),None,
                                        projection='compact_multiline',lean_reads=True)
                        service=ToolService(arm,host,compiler,files)
                        try:
                            schema = json.dumps(service.tools, ensure_ascii=False, separators=(',', ':')).encode()
                            assert schema == (args.prompts / (arm + '-schema.json')).read_bytes()
                            parts = {'system':(args.prompts / (arm + '-system.txt')).read_bytes(),
                                     'task':task['text'].encode(),'schema':schema}
                            nav = Navigator(service.call, arm, count, sum(count(p) for p in parts.values()))
                            stopped = None
                            try:
                                navigation = nav.run(task['text'], task['category'])
                            except CellStop as exc:
                                stopped = exc
                                row.update(status=exc.status, reason=str(exc))
                                navigation = nav.evidence(task['text'])
                            frozen, nav_sha = freeze(navigation)
                            (folder / 'navigation.json').write_bytes(frozen)
                            row['navigation_sha256'] = nav_sha
                            # Evaluation starts only after immutable evidence is on disk.
                            assert sha((folder/'navigation.json').read_bytes())==nav_sha
                            revision,modules=compiler.describe(files)
                            evaluator=PublicEvaluator(sdk,manifest['project']['name'],assertions=rust_check(task),receipt_dir=folder)
                            bkey=(task['id'],size)
                            if stopped is None:
                                if bkey not in baselines:
                                    baseline=evaluator(files,revision)
                                    write(args.output/(task['id']+'-'+size+'-baseline.json'),baseline)
                                    baselines[bkey]=baseline['status']
                                    if '---- h5_public_acceptance::acceptance stdout ----' not in baseline.get('test',{}).get('stdout',''):
                                        raise RuntimeError('PUBLIC_BASELINE_FAILURE_NOT_ACCEPTANCE_ASSERTION')
                                if baselines[bkey]!='FAIL':raise RuntimeError('PUBLIC_ACCEPTANCE_BASELINE_NOT_FAIL')
                            changes=[]; missing=[]
                            for target,old,new in task['changes']:
                                module,name=target.rsplit('.',1)
                                original=source_function(files[manifest['modules'][module]].decode(),name)
                                if original.count(old)!=1:raise RuntimeError('PUBLIC_REFERENCE_ANCHOR_NOT_UNIQUE')
                                replacement=original.replace(old,new)
                                if not covered(navigation,target,original):missing.append(target)
                                changes.append((target,original,replacement,manifest['modules'][module]))
                            row['missing_public_evidence']=missing
                            row['baseline_acceptance'] = baselines.get(bkey)
                            row['covered_targets'] = [t for t, *_ in changes if t not in missing]
                            row['target_count'] = len(changes)
                            if stopped is not None:
                                pass
                            elif missing:
                                row['status']='INCOMPLETE'
                                row['reason']='PUBLIC_EVIDENCE_MISSING'
                            else:
                                host.evaluator=evaluator
                                if arm=='N':
                                    arguments={'view_id':nav.view,'edits':[{'kind':'function','target':target,'source':new}
                                                                          for target,old,new,path in changes]}
                                else:
                                    arguments={'view_id':nav.view,'replacements':[{'path':path,'old':old,'new':new}
                                                                                 for target,old,new,path in changes]}
                                try:
                                    prepared=json.loads(nav.pages('prepare_change',arguments))
                                    row['prepare_status']=prepared.get('status')
                                    if prepared.get('status')!='PREPARED':
                                        row.update(status='INCOMPLETE',reason='OTHER_PREPARE_NOT_PASS',prepare=prepared)
                                    else:
                                        published=json.loads(nav.pages('publish_change',{'proposal_id':prepared['proposal_id']}))
                                        row['publication']=published
                                        row['independent_acceptance']='PASS'
                                        row['status']='PASS' if published.get('status')=='PUBLISHED' and published.get('fresh_authority_matches') is True else 'INCOMPLETE'
                                        row['reason']=None if row['status']=='PASS' else 'OTHER_PUBLICATION_UNVERIFIED'
                                except CellStop as exc:
                                    row.update(status=exc.status, reason=str(exc))
                                    if nav.calls and nav.calls[-1]['name'] == 'publish_change':
                                        row['publication_reply_at_stop'] = nav.calls[-1]['reply']
                            row['source_unchanged']=project_source_loader(root/'alva.toml')()==files
                            if not row['source_unchanged']:raise RuntimeError('SOURCE_SNAPSHOT_CHANGED')
                            components={name:{'bytes':len(data),'tokens':count(data),'sha256':sha(data)} for name,data in parts.items()}
                            for index,call in enumerate(nav.calls):
                                data=call['reply'].encode();components[f'reply_{index}']={'bytes':len(data),'tokens':count(data),'sha256':sha(data)}
                            row['context_tokens']=sum(v['tokens'] for v in components.values())
                            assert row['context_tokens'] == nav.tokens
                            row['context_bytes']=sum(v['bytes'] for v in components.values())
                            row['components']=components; row['tool_calls']=len(nav.calls)
                            write(folder/'calls.json',nav.calls)
                            row['call_sequence_sha256']=sha(canonical(nav.calls))
                            row['navigation_file_unchanged']=sha((folder/'navigation.json').read_bytes())==nav_sha
                            if not row['navigation_file_unchanged']:raise RuntimeError('NAVIGATION_FREEZE_CHANGED')
                        finally:service.close()
                except Exception as exc:
                    hold=type(exc).__name__+':'+str(exc)
                    row.update(status='INFRASTRUCTURE_HOLD',reason=hold)
                rows.append(row);write(folder/'result.json',row)
                print(json.dumps({k:row.get(k) for k in ['task','size','arm','status','reason','context_tokens','missing_public_evidence','covered_targets']}),flush=True)
                write(args.output/'progress.json',{'completed':len(rows),'hold':hold})
    write(args.output/'results.json',rows)
    scoring=score(rows,draw,synthetic=True);write(args.output/'score.json',scoring)
    arithmetic=independent_arithmetic(rows,scoring,draw);write(args.output/'arithmetic-check.json',arithmetic)
    print(json.dumps({'cells':len(rows),'pass':sum(r['status']=='PASS' for r in rows),'hold':hold,'score':scoring['status']}),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('core','binary','tokenizer','toolchain','registry','corpus','prompts','method','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--batch', choices=('original','new'), required=True)
    p.add_argument('--enrollment', type=Path, required=True)
    run(p.parse_args())
