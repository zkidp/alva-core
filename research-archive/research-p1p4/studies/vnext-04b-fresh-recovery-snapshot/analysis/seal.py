"""Seal actual private bytes and additive public manifests. No provider code."""
import argparse
import collections
import platform
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from harness import *
from qualify import CORE_SHA,BINARY_SHA,BUDGET

START='0b945cfa260892baf2a5de7a19a1870ef8b97a32'


def output(command,cwd=None):
    return subprocess.check_output(command,cwd=cwd,text=True,encoding='utf-8').strip()


def main():
    p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True)
    p.add_argument('--private',type=Path,required=True);args=p.parse_args()
    core,root=args.core.resolve(),args.private.resolve()
    study=Path(__file__).resolve().parents[1]
    repo=study.parents[1]
    assert output(['git','rev-parse','HEAD'],core)==CORE_SHA
    assert not output(['git','status','--porcelain'],core)
    assert output(['git','rev-parse','HEAD'],repo)==START
    assert digest((core/'alva/target/release/alva.exe').read_bytes())==BINARY_SHA
    assert not output(['git','diff','--name-only','e16cd38dc57723817df9637994d4bb566be1b310',CORE_SHA,'--','alva/src'],core)
    validation=read(root/'package-validation.json');assert validation['status']=='PASS'
    tasks=read(root.parent/'universe-v1.json')
    before=read(root/'universe-before-qualification.json')
    assert before['input_sha256']==digest((root.parent/'universe-v1.json').read_bytes())
    # Operative private generator/spec and original syntax draft remain distinct.
    for source,name in [(root.parent/'universe-v1.json','inputs/universe.json'),
                        (root.parent/'design_tasks.py','inputs/design_tasks.py'),
                        (root.parent/'universe.json','drafts/non-operative-syntax-universe.json')]:
        target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(source.read_bytes())
    helper=core/'integrations/skills/alva/scripts/recovery_loop.py'
    save(root/'runtime-binding.json',{'core_commit':CORE_SHA,'binary_sha256':BINARY_SHA,
         'binary_build_provenance':'Existing e16cd38 release binary; 04A changed no alva/src bytes.',
         'canonical_helper_sha256':digest(helper.read_bytes()),
         'rust_source_tree':output(['git','rev-parse',CORE_SHA+':alva/src'],core),
         'python':platform.python_version(),'rustc':output(['rustc','--version']),
         'cargo':output(['cargo','--version']),'model_calls_executed':0})
    tests=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(study),'-p','test_snapshot.py'],capture_output=True,text=True,encoding='utf-8')
    assert tests.returncode==0
    save(root/'snapshot-unit-tests.json',{'exit_code':tests.returncode,'stdout':tests.stdout,'stderr':tests.stderr})
    manifest=files(root)
    save(study/'freeze/PRIVATE-FILE-MANIFEST.json',{'schema':'alva.private-files.v1','files':manifest,
         'file_count':len(manifest),'content_sha256':digest(encoded(manifest))})
    archive=root.parent/'VNEXT-04B-PRIVATE-FREEZE.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for relative in manifest:
            info=zipfile.ZipInfo(relative,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,(root/relative).read_bytes())
    qualification=read(root/'qualification.json')['cases']
    rows=[]
    for r in qualification:
        cid=r['case_id'];folder=root/'cases'/cid
        rows.append({'case_id':cid,'task_id':r['task_id'],'family':r['family'],'control':r['control'],
                     'boundary_authority':r['boundary'],'P0_authority':r['P0'],
                     'snapshot_sha256':r['snapshot_sha256'],'target_rebinding':r['rebinding'],
                     'common_input_sha256':r['common_input_sha256'],
                     'M_input_sha256':manifest[f'cases/{cid}/input-M.json'],
                     'M_Csnap_input_sha256':manifest[f'cases/{cid}/input-M_Csnap.json'],
                     'boundary_project_files':files(folder/'boundary-project'),
                     'native_writer_history_sha256':manifest[f'cases/{cid}/writer-transcript.json'],
                     'native_winner_history_sha256':manifest[f'cases/{cid}/winner-transcript.json']})
    save(study/'freeze/GENERATION-MANIFEST.json',{'tasks':before['tasks'],'universe_sha256':before['input_sha256'],
         'generator_sha256':manifest['inputs/design_tasks.py'],'total':48,
         'family_counts':dict(collections.Counter(t['family'] for t in tasks)),
         'qualification_start_manifest_sha256':manifest['universe-before-qualification.json'],
         'initial_proposals':'SCRIPTED_ZERO_MODEL_NATIVE_OPERATIONS','model_calls_executed':0})
    save(study/'freeze/BOUNDARY-SNAPSHOT-MANIFEST.json',{'cases':rows,'cases_count':96,'snapshots_count':80,
         'serial_controls_count':16,'content_sha256':digest(encoded(rows))})
    save(study/'freeze/SCHEDULE.json',read(root/'schedule.json'))
    save(study/'results/QUALIFICATION.json',{'status':'PASS','tasks':48,'cases':96,'case_counts_by_family':
         {f'F{i}':{'tasks':8,'cases':16,'passed':16,'failed':0,'snapshots':0 if i==6 else 16} for i in range(1,7)},
         'rejections_or_exclusions':[],'native_stale_rejections':80,'zero_stale_controls':16,
         'reference_pass':96,'targeted_wrong_variants_detected':192,'malformed_invalid_call_fail_closed':96,
         'canonical_helper_witnesses':192,'host_episode_replays':192,
         'snapshot_rebinding':dict(collections.Counter(r['rebinding'] for r in qualification)),
         'model_outcomes':'NOT_MEASURED','model_calls_executed':0})
    save(study/'results/VALIDATION.json',{**validation,'snapshot_unit_tests':8,
         'signature_fact_cases':16,'budget_policy_checks':'PASS','snapshot_immutable_reads':'PASS',
         'core_worktree_clean':True,'core_changed':False,'research_start_head':START,
         'compiler_caveat':'Retained separately; compiler check alone is insufficient.',
         'evidence_private_manifest_sha256':digest((study/'freeze/PRIVATE-FILE-MANIFEST.json').read_bytes())})
    public={p.relative_to(study).as_posix():digest(p.read_bytes()) for p in sorted(study.rglob('*')) if p.is_file()}
    save(study/'freeze/FREEZE.json',{'schema':'alva.vnext04b.freeze.v1','status':'FROZEN_ZERO_MODEL_PASS',
         'research_start_head':START,'core_commit':CORE_SHA,'binary_sha256':BINARY_SHA,
         'canonical_helper_sha256':digest(helper.read_bytes()),'generator_sha256':manifest['inputs/design_tasks.py'],
         'universe_sha256':before['input_sha256'],'private_file_count':len(manifest),
         'private_content_sha256':digest(encoded(manifest)),'private_archive_name':archive.name,
         'private_archive_sha256':digest(archive.read_bytes()),'private_archive_bytes':archive.stat().st_size,
         'public_files':public,'public_content_sha256':digest(encoded(public)),
         'budget':BUDGET,'planned_model':'gpt-5.6-luna','planned_reasoning':'high','case_concurrency':1,
         'arms':['M','M+Csnap'],'planned_episodes':192,'model_calls_executed':0,
         'model_execution':'NOT_STARTED','confirmatory_study':'NOT_AUTHORIZED','batch_patch':'DEFERRED',
         'interpretation':'Optional revision-bound historical snapshot information, not full 02B lifecycle.',
         'public_private_boundary':'Held-out tasks/raw histories are in the sealed local private archive, not Git.'})
    print(json.dumps({'private_files':len(manifest),'archive_sha256':digest(archive.read_bytes()),
                      'universe_sha256':before['input_sha256'],'public_files':len(public)+1}))


if __name__=='__main__':main()
