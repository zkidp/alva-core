"""Versioned Linux slot runner. Uses the pinned upstream DefaultAgent loop."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import threading
import yaml

from minisweagent.agents.default import DefaultAgent
from transfer_runtime import AuditedDockerEnvironment, ProviderModel, LIMITS, MODEL_IDS, encoded, save
from engineering_metrics import action_counts

PIN="04d809ceab9df28f9adaed044884180159172930"
SWE_PIN="c7c22a916c9215e709722bc5ab18df4062dc6248"

def command(args,**kwargs):
    return subprocess.run(args,capture_output=True,**kwargs)

def file_sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def archive_tree(source,destination):
    source,destination=Path(source),Path(destination)
    if destination.exists(): raise RuntimeError("ARCHIVE_ALREADY_EXISTS")
    manifest=[{"path":p.relative_to(source).as_posix(),"bytes":p.stat().st_size,"sha256":file_sha(p)} for p in sorted(source.rglob("*")) if p.is_file()]
    save(source/"ARCHIVE-MANIFEST.json",manifest)
    shutil.copytree(source,destination)
    for item in manifest:
        p=destination/item["path"]
        if p.stat().st_size!=item["bytes"] or file_sha(p)!=item["sha256"]: raise RuntimeError("ARCHIVE_INTEGRITY_FAILURE")
    if file_sha(source/"ARCHIVE-MANIFEST.json")!=file_sha(destination/"ARCHIVE-MANIFEST.json"): raise RuntimeError("ARCHIVE_MANIFEST_MISMATCH")
    return {"destination":str(destination),"files":len(manifest),"bytes":sum(m["bytes"] for m in manifest),"manifest_sha256":file_sha(source/"ARCHIVE-MANIFEST.json")}

def evaluate(root,dataset,instance,patch,slot_id,timeout=1800):
    root=Path(root); root.mkdir(parents=True,exist_ok=False)
    predictions=[{"instance_id":instance,"model_name_or_path":"p1transfer","model_patch":patch}]
    save(root/"predictions.json",predictions)
    run_id="p1transfer-"+slot_id.lower()
    argv=[sys.executable,"-m","swebench.harness.run_evaluation","--dataset_name",str(dataset),"--instance_ids",instance,"--predictions_path",str(root/"predictions.json"),"--max_workers","1","--timeout",str(timeout),"--cache_level","base","--clean","false","--run_id",run_id]
    save(root/"command.json",argv)
    try:
        p=command(argv,cwd=root,timeout=timeout+1200)
    except subprocess.TimeoutExpired:
        return {"status":"INFRA_EVALUATOR_TIMEOUT","resolved":None}
    save(root/"stdout.txt",p.stdout); save(root/"stderr.txt",p.stderr)
    report_path=root/f"p1transfer.{run_id}.json"
    if p.returncode or not report_path.exists(): return {"status":"INFRA_EVALUATOR_FAILURE","returncode":p.returncode,"resolved":None}
    report=json.loads(report_path.read_text())
    log_path=root/'logs'/'run_evaluation'/run_id/'p1transfer'/instance/'run_instance.log'
    patch_failed=log_path.is_file() and '>>>>> Patch Apply Failed' in log_path.read_text(errors='replace')
    if patch_failed:
        return {'status':'PATCH_APPLY_FAILED','resolved':False,'patch_apply_failure':True,'run_id':run_id,'report':report,'detail':None}
    empty=instance in report.get("empty_patch_ids",[])
    if instance in report.get("error_ids",[]) or (not empty and instance not in report.get("completed_ids",[])):
        return {"status":"INFRA_EVALUATOR_FAILURE","resolved":None,"report":report}
    detailed=root/"logs"/"run_evaluation"/run_id/"p1transfer"/instance/"report.json"
    detail=json.loads(detailed.read_text()) if detailed.exists() else None
    return {"status":"EMPTY_PATCH" if empty else "COMPLETE","resolved":instance in report.get("resolved_ids",[]),"patch_apply_failure":None if empty else False,"run_id":run_id,"report":report,"detail":detail}

def run_slot(slot,settings,transport=None):
    local=Path(settings["local_root"])/slot["slot_id"]
    if local.exists(): raise RuntimeError("SLOT_ALREADY_EXISTS_NO_RETRY")
    if shutil.disk_usage(settings["docker_root"]).free<20*1024**3: raise RuntimeError("LOCAL_RESERVE_UNAVAILABLE")
    local.mkdir(parents=True)
    started=time.time(); save(local/"slot.json",slot)
    upstream=Path(settings["mini_repo"])
    for repo,pin in [(upstream,PIN),(Path(settings["swe_repo"]),SWE_PIN)]:
        assert command(["git","-C",str(repo),"rev-parse","HEAD"]).stdout.decode().strip()==pin
    cfg=yaml.safe_load(command(["git","-C",str(upstream),"show",PIN+":src/minisweagent/config/benchmarks/swebench.yaml"]).stdout)
    # Dataset is host-only; only problem_statement and base_commit enter runtime.
    row=next(r for r in json.loads(Path(settings["dataset"]).read_text()) if r["instance_id"]==slot["instance_id"])
    assert hashlib.sha256(row["problem_statement"].encode()).hexdigest()==slot["problem_statement_sha256"]
    assert row["base_commit"]==slot["base_commit"]
    image="swebench/sweb.eval.x86_64."+slot["instance_id"].replace("__","_1776_").lower()+":latest"
    limits=dict(settings.get("limits",LIMITS))
    env=None; model=None; result={"slot":slot,"scientific":slot["phase"]=="FORMAL","started":started}
    image_preexisting=command(["docker","image","inspect",image]).returncode==0
    pinned_reference=settings.get('images',{}).get(slot['instance_id'],{}).get('reference')
    digest_preexisting=bool(pinned_reference and command(['docker','image','inspect',pinned_reference]).returncode==0)
    disk_samples=[]; sampling_stop=threading.Event()
    def sample_disk():
        while not sampling_stop.is_set():
            usage=shutil.disk_usage(settings['docker_root'])
            disk_samples.append({'time_unix':time.time(),'free_bytes':usage.free,'used_bytes':usage.used})
            sampling_stop.wait(5)
    sampling_thread=threading.Thread(target=sample_disk,daemon=True); sampling_thread.start()
    try:
        if pinned_reference:
            binding=settings['images'][slot['instance_id']]
            pulled=command(['docker','pull',binding['reference']],timeout=600)
            save(local/'image-pull.txt',pulled.stdout+pulled.stderr)
            if pulled.returncode: raise RuntimeError('FROZEN_IMAGE_UNAVAILABLE')
            pinned=command(['docker','image','inspect','--format','{{.Id}}',binding['reference']])
            if pinned.returncode: raise RuntimeError('FROZEN_IMAGE_UNAVAILABLE')
            tagged=command(['docker','tag',binding['reference'],image])
            if tagged.returncode: raise RuntimeError('FROZEN_IMAGE_TAG_FAILURE')
            result['image_binding']={**binding,'local_image_id':pinned.stdout.decode().strip()}
        # Upstream environment executes inside a fresh disposable container.
        # Host archive/dataset/API credentials are not mounted or forwarded.
        ec={k:v for k,v in cfg["environment"].items() if k!="environment_class"}
        env=AuditedDockerEnvironment(image=image,archive=local/"actions",limits=limits,pull_timeout=600,run_args=["--rm","--label","alva.study=p1-transfer","--label","alva.slot="+slot["slot_id"]],**ec)
        # Restore the published base, not an image-setup commit or an evaluation
        # worktree. Reset is restricted to this newly created /testbed container.
        base=slot["base_commit"]
        if len(base)!=40 or any(ch not in '0123456789abcdef' for ch in base): raise RuntimeError("INVALID_BASE_COMMIT")
        setup=command(["docker","exec",env.container_id,"bash","-c",f"cd /testbed && git reset --hard {base} && git clean -fd && git rev-parse HEAD && git status --porcelain"],timeout=120)
        save(local/"fresh-checkout.txt",setup.stdout+setup.stderr)
        if setup.returncode: raise RuntimeError("FRESH_CHECKOUT_FAILURE")
        checked=command(["docker","exec",env.container_id,"git","-C","/testbed","rev-parse","HEAD"],timeout=30)
        if checked.stdout.decode().strip()!=base: raise RuntimeError("BASE_REVISION_MISMATCH")
        model=ProviderModel(slot["provider"],slot["arm"],cfg["model"],local/"provider",limits,transport)
        agent=DefaultAgent(model,env,system_template=cfg["agent"]["system_template"],instance_template=cfg["agent"]["instance_template"],step_limit=limits["requests"],cost_limit=0,wall_time_limit_seconds=limits["wall_seconds"],output_path=local/"trajectory.json")
        terminal=agent.run(task=row["problem_statement"])
        result.update({"terminal":terminal.get("exit_status"),"generation_requests":model.requests,"usage":model.usage,"events":model.events,"tool_actions":len(env.actions)})
        # Always archive authoritative final diff, including on budget/model stop.
        diff=command(["docker","exec",env.container_id,"git","-C","/testbed","diff","--binary",base],timeout=60)
        save(local/"final-worktree.diff",diff.stdout)
        status=command(["docker","exec",env.container_id,"git","-C","/testbed","status","--porcelain"],timeout=60)
        save(local/"final-status.txt",status.stdout)
        diffcheck=command(["docker","exec",env.container_id,"git","-C","/testbed","diff","--check",base],timeout=60)
        save(local/"diff-check.txt",diffcheck.stdout+diffcheck.stderr)
        outside=command(["docker","diff",env.container_id],timeout=60)
        save(local/"container-diff.txt",outside.stdout)
        patch=terminal.get("submission","") if terminal.get("exit_status")=="Submitted" else diff.stdout.decode("utf-8",errors="strict")
        save(local/"prediction.patch",patch.encode())
        result["patch_sha256"]=hashlib.sha256(patch.encode()).hexdigest()
        result["patch_bytes"]=len(patch.encode())
        result["safety"]={"failed_actions":sum(a.get("result",{}).get("returncode",0)!=0 for a in env.actions),"timeouts":sum(a.get("result",{}).get("extra",{}).get("exception_type")=="TimeoutExpired" for a in env.actions),"invalid_calls":sum("invalid_call_request" in e for e in model.events),"patch_extraction_failure":diff.returncode!=0,"diff_check_failure":diffcheck.returncode!=0,"outside_repo_changed_paths":[line for line in outside.stdout.decode(errors="replace").splitlines() if len(line)>2 and not (line[2:]=="/testbed" or line[2:].startswith("/testbed/"))],"outside_repo_detection":"docker diff final changed layer paths, not complete write-event history","empty_patch":not bool(patch.strip()),"binary_patch":"GIT binary patch" in patch,"large_patch":len(patch.encode())>1024*1024}
        result['safety_denominators']={'observed_action_results':sum('result' in a for a in env.actions),'dispatched_actions':len(env.actions),'returned_responses':len(list((local/'provider').glob('*-response.json'))),'patch_extraction_attempts':1,'diff_check_attempts':1,'docker_diff_success':outside.returncode==0,'extracted_predictions':int(diff.returncode==0),'evaluation_attempts':1}
        if outside.returncode: result['safety']['outside_repo_changed_paths']=None
        result["churn"]={"files_touched":sum(line.startswith("diff --git ") for line in patch.splitlines()),"lines_added":sum(line.startswith('+') and not line.startswith('+++') for line in patch.splitlines()),"lines_deleted":sum(line.startswith('-') and not line.startswith('---') for line in patch.splitlines())}
        result['churn'].update(action_counts(env.actions))
        # Close this exact study container before evaluator launch.
        cid=env.container_id
        command(["docker","rm","-f",cid],timeout=90); env.container_id=None
        result["evaluation"]=evaluate(local/"evaluator",settings["dataset"],slot["instance_id"],patch,slot["slot_id"])
        result["status"]="INFRA_INVALID" if str(result["terminal"]).startswith("INFRA_") or result["evaluation"]["status"].startswith("INFRA_") or diff.returncode else "TERMINAL"
    except Exception as exc:
        result.update({"status":"INFRA_INVALID","exception_type":type(exc).__name__})
        # Log safe developer errors without any credential or raw header content.
        if isinstance(exc,RuntimeError) and str(exc).isupper(): result["reason"]=str(exc)
    finally:
        # Preserve genuine partial usage/action records even on an unexpected
        # host exception. Missing response usage stays missing, never zero.
        if model is not None:
            result.update({'generation_requests':model.requests,'usage':model.usage,'events':model.events})
        if env is not None: result['tool_actions']=len(env.actions)
        if env is not None and env.container_id:
            command(["docker","rm","-f",env.container_id],timeout=90); env.container_id=None
        sampling_stop.set(); sampling_thread.join(timeout=6)
    save(local/'disk-samples.json',disk_samples)
    result['minimum_sampled_free_bytes']=min(s['free_bytes'] for s in disk_samples)
    result['maximum_sampled_used_bytes']=max(s['used_bytes'] for s in disk_samples)
    result["wall_seconds"]=time.time()-started
    result["local_free_bytes_after"]=shutil.disk_usage(settings["docker_root"]).free
    save(local/"RESULT.json",result)
    manifest=archive_tree(local,Path(settings["nas_root"])/slot["slot_id"])
    if not image_preexisting:
        # No force/prune/global cleanup: only the exact image acquired by this
        # slot, after its immutable evidence is verified on NAS.
        cleanup=command(['docker','image','rm',image],timeout=120)
        save(Path(settings['local_root'])/(slot['slot_id']+'-cleanup.json'),{'image':image,'preexisting':False,'returncode':cleanup.returncode,'output':(cleanup.stdout+cleanup.stderr).decode(errors='replace')})
        if pinned_reference and not digest_preexisting:
            cleanup_digest=command(['docker','image','rm',pinned_reference],timeout=120)
            save(Path(settings['local_root'])/(slot['slot_id']+'-digest-cleanup.json'),{'reference':pinned_reference,'preexisting':False,'returncode':cleanup_digest.returncode})
    # Minimal outward health only; outcome remains in immutable private archive.
    return {"slot_id":slot["slot_id"],"status":result["status"],"archive":manifest}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--schedule",type=Path,required=True); ap.add_argument("--settings",type=Path,required=True)
    args=ap.parse_args(); settings=json.loads(args.settings.read_text()); schedule=json.loads(args.schedule.read_text())
    formal=any(s['phase']=='FORMAL' for s in schedule)
    if formal:
        import fcntl
        lock_path=Path(settings['local_root']).parent/'formal-execution.lock'
        lock=lock_path.open('a')
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        from formal_gate import validate_freeze
        validate_freeze(args.schedule,args.settings)
    for slot in schedule:
        if formal:
            validate_freeze(args.schedule,args.settings)
            prior=Path(settings['nas_root'])/slot['slot_id']
            local=Path(settings['local_root'])/slot['slot_id']
            if prior.exists():
                manifest=json.loads((prior/'ARCHIVE-MANIFEST.json').read_text())
                for item in manifest:
                    p=prior/item['path']
                    if not p.is_file() or p.stat().st_size!=item['bytes'] or file_sha(p)!=item['sha256']:
                        raise RuntimeError('PRIOR_ARCHIVE_INTEGRITY_FAILURE')
                previous=json.loads((prior/'RESULT.json').read_text())
                if previous['slot']!=slot or previous['status']!='TERMINAL':
                    raise RuntimeError('PRIOR_INFRA_SLOT_REQUIRES_ADDITIVE_REVIEW')
                print(json.dumps({'slot_id':slot['slot_id'],'status':'ALREADY_ARCHIVED_NOT_RERUN'}),flush=True)
                continue
            if local.exists(): raise RuntimeError('INCOMPLETE_PRIOR_SLOT_NO_BLIND_RETRY')
            while shutil.disk_usage(settings['docker_root']).free<20*1024**3:
                print(json.dumps({'status':'PAUSED_LOCAL_RESERVE','next_slot':slot['slot_id']}),flush=True)
                time.sleep(60)
        health=run_slot(slot,settings)
        print(json.dumps(health),flush=True)
        if health["status"]=="INFRA_INVALID": return 2
    return 0

if __name__=="__main__": sys.exit(main())
