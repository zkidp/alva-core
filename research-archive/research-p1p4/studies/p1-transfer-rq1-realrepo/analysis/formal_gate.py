"""Fail-closed checks for an immutable, pushed, outcome-blind formal bundle."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess

ROOT=Path(__file__).resolve().parents[1]

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_freeze(schedule_path,settings_path):
    freeze_path=ROOT/'FORMAL-FREEZE.json'
    f=json.loads(freeze_path.read_text())
    if f['status']!='PASS' or not all(f['gates'].values()): raise RuntimeError('FORMAL_GATE_NOT_PASS')
    receipt=json.loads((ROOT/'execution-receipt.json').read_text())
    if not (receipt['origin_head']==receipt['head'] and receipt['clean'] is True and receipt['freeze_sha256']==sha(freeze_path)):
        raise RuntimeError('FORMAL_COMMIT_RECEIPT_INVALID')
    for item in f['files']:
        if sha(ROOT/item['path'])!=item['sha256']: raise RuntimeError('FROZEN_SCIENTIFIC_INPUT_DRIFT')
    schedule=json.loads(Path(schedule_path).read_text());settings=json.loads(Path(settings_path).read_text())
    if sha(schedule_path)!=f['schedule_sha256'] or sha(settings_path)!=f['settings_sha256']:
        raise RuntimeError('FROZEN_EXECUTION_BINDING_DRIFT')
    if len(schedule)!=96 or len({s['slot_id'] for s in schedule})!=96: raise RuntimeError('INVALID_FORMAL_SCHEDULE')
    if platform.python_version()!=f['runtime']['python']: raise RuntimeError('PYTHON_RUNTIME_DRIFT')
    for key,pin in [('mini_repo',f['runtime']['mini_swe_agent']),('swe_repo',f['runtime']['swe_bench'])]:
        p=subprocess.run(['git','-C',settings[key],'rev-parse','HEAD'],capture_output=True,check=True)
        if p.stdout.decode().strip()!=pin: raise RuntimeError('UPSTREAM_REVISION_DRIFT')
        dirty=subprocess.run(['git','-C',settings[key],'status','--porcelain','--untracked-files=no'],capture_output=True,check=True)
        if dirty.stdout.strip(): raise RuntimeError('UPSTREAM_TRACKED_SOURCE_DIRTY')
    if sha(settings['dataset'])!=f['runtime']['dataset_sha256']: raise RuntimeError('DATASET_DRIFT')
    return {'status':'PASS','operative_commit':receipt['head']}
