"""Independent package/host checks and native Rust behavioral cross-check.

Run before final manifest sealing. All outputs are additive. No provider calls.
"""
import argparse
import concurrent.futures
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from harness import *
from session import Episode
from analysis.evaluator import evaluate


def rust_check(core, work, cid, folder, specification):
    destination=work/cid
    destination.mkdir(parents=True,exist_ok=False)
    binary=core/'alva/target/release/alva.exe'
    env=dict(os.environ,CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(work/'target'))
    command=[str(binary),'project','build',str(folder/'reference-project/alva.toml'),'--out-dir',str(destination)]
    built=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',env=env)
    assert built.returncode==0, built.stderr
    crate=next(p.parent for p in destination.rglob('Cargo.toml'))
    tests=['\n#[cfg(test)] mod frozen_host_behavioral_checks {\n']
    count=0
    for index, obligation in enumerate(specification):
        for example in obligation['examples']:
            module,name=example['function'].rsplit('.',1)
            args=', '.join(str(x)+'i64' for x in example['args'])
            tests.append(f'#[test] fn obligation_{index}_{count}() {{ assert_eq!(super::{module.replace(".","_")}::{name}({args}), {example["expected"]}i64); }}\n')
            count+=1
    tests.append('}\n')
    # Build artifact instrumentation only; no ALVA source or AIR alteration.
    library=crate/'src/lib.rs'
    with library.open('a',encoding='utf-8',newline='\n') as f:
        f.write(''.join(tests))
    testcommand=['cargo','test','--offline','--locked','--manifest-path',str(crate/'Cargo.toml')]
    tested=subprocess.run(testcommand,capture_output=True,text=True,encoding='utf-8',env=env)
    assert tested.returncode==0, tested.stdout+tested.stderr
    return {'case_id':cid,'status':'PASS','assertions':count,'build_command':command,
            'build_stdout':built.stdout,'build_stderr':built.stderr,'test_command':testcommand,
            'test_stdout':tested.stdout,'test_stderr':tested.stderr,
            'generated_sources':{p.relative_to(crate).as_posix():digest(p.read_bytes()) for p in crate.rglob('*') if p.is_file()},
            'authority':authority(folder/'reference-project')}


def main():
    p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True)
    p.add_argument('--private',type=Path,required=True);p.add_argument('--universe',type=Path,required=True)
    p.add_argument('--rust-work',type=Path,required=True);args=p.parse_args()
    core,root,work=args.core.resolve(),args.private.resolve(),args.rust_work.resolve()
    tasks={t['task_id']:t for t in read(args.universe)}
    results=read(root/'qualification.json')['cases']
    assert len(results)==96 and all(r['status']=='PASS' for r in results)
    assert Counter(r['family'] for r in results)=={f'F{i}':16 for i in range(1,7)}
    assert len(read(root/'schedule.json'))==192
    assert sum(r['snapshot_sha256'] is not None for r in results)==80
    assert sum(r['control'] for r in results)==16
    # Freeze equality is byte equality of common messages, not merely similar task IDs.
    host_results=[]
    with tempfile.TemporaryDirectory(prefix='alva04b-host-audit-') as temp:
        for row in results:
            cid=row['case_id'];folder=root/'cases'/cid
            baseline=read(folder/'input-M.json');treatment=read(folder/'input-M_Csnap.json')
            assert baseline['messages']==treatment['messages']
            assert treatment['tools'][:-1]==baseline['tools']
            assert treatment['tools'][-1]['function']['name']=='read_boundary_recovery_snapshot'
            frozen_before=files(folder)
            for arm in ('M','M+Csnap'):
                episode=Episode(core,folder,Path(temp)/(cid+arm),arm,frozen_before)
                try:
                    assert episode.first_request== (baseline if arm=='M' else treatment)
                    before=authority(episode.scratch)
                    observed=episode.dispatch('read_boundary_recovery_snapshot',{})
                    assert observed['ok']==(arm=='M+Csnap' and not row['control'])
                    assert authority(episode.scratch)==before
                    for forbidden in ('begin_recovery','inspect_recovery_context','register_recovery_intent','stage_text_patch'):
                        assert episode.dispatch(forbidden,{})['error_code']=='HOST_TOOL_NOT_EXPOSED'
                    assert episode.verification=='UNKNOWN'
                    if row['control']:
                        committed=episode.dispatch('commit_transaction',{})
                        assert committed['ok'],committed
                    else:
                        sequence=read(folder/'witness-transcript.json')[2:]
                        for item in sequence:
                            req=item['request']
                            result=episode.dispatch(req['tool'],{k:v for k,v in req.items() if k not in ('tool','request_id')})
                            assert result['ok'],result
                    assert episode.committed and episode.verification=='UNKNOWN'
                    final=evaluate(episode.binary,episode.scratch,graph(episode.binary,episode.scratch),tasks[row['task_id']]['final_evaluator'])
                    assert final['joint_correctness']
                    episode.complete_from_host_verifier('PASSED')
                    host_results.append({'case_id':cid,'arm':arm,'PASS':True,'calls':episode.usage['tool_calls'],
                                         'verification_before_host':'UNKNOWN','verification_after_host':episode.verification})
                finally:episode.close()
            assert files(folder)==frozen_before,'host mutated frozen inputs'
            print('HOST',cid,'PASS',flush=True)
    save(root/'host-adapter-validation.json',host_results)
    work.mkdir(parents=True,exist_ok=False)
    rust_results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        pending={pool.submit(rust_check,core,work,r['case_id'],root/'cases'/r['case_id'],tasks[r['task_id']]['final_evaluator']):r for r in results}
        for future in concurrent.futures.as_completed(pending):
            result=future.result();rust_results.append(result)
            save(root/'rust-validation'/(result['case_id']+'.json'),result)
            print('RUST',result['case_id'],'PASS',flush=True)
    save(root/'package-validation.json',{'status':'PASS','tasks':48,'cases':96,'snapshots':80,'controls':16,
                                       'byte_identical_message_pairs':96,'host_adapter_replays':len(host_results),
                                       'native_rust_behavioral_cases':len(rust_results),
                                       'native_rust_assertions':sum(r['assertions'] for r in rust_results),
                                       'model_calls_executed':0,'model_execution':'NOT_STARTED'})


if __name__=='__main__':main()
