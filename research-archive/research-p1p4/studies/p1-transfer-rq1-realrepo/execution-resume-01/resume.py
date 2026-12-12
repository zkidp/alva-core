"""Additive operational review; never changes the frozen per-slot runner."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

MANIFEST = 'e4f2846c9665592689075b4adf160b4a9d9c1bf778b5f12ebeeb091bdf511b10'
FREEZE = '98436f11d16e2362a1165a36f0cc53d1c4dc240d0b54ca03d67ad401da9f776f'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def archived(slot, settings, reviewed_hash=MANIFEST):
    prior = Path(settings['nas_root']) / slot['slot_id']
    local = Path(settings['local_root']) / slot['slot_id']
    if not prior.exists():
        if local.exists(): raise RuntimeError('INCOMPLETE_PRIOR_SLOT_NO_BLIND_RETRY')
        if slot['slot_id'] <= 'formal-013': raise RuntimeError('REVIEWED_PREFIX_MISSING')
        return False
    manifest = prior / 'ARCHIVE-MANIFEST.json'
    rows = json.loads(manifest.read_text())
    for row in rows:
        p = prior / row['path']
        if not p.resolve().is_relative_to(prior.resolve()): raise RuntimeError('UNSAFE_MANIFEST_PATH')
        if not p.is_file() or p.stat().st_size != row['bytes'] or sha(p) != row['sha256']:
            raise RuntimeError('PRIOR_ARCHIVE_INTEGRITY_FAILURE')
    value = json.loads((prior / 'RESULT.json').read_text())
    if value['slot'] != slot: raise RuntimeError('SLOT_IDENTITY_DRIFT')
    if slot['slot_id'] == 'formal-013':
        allowed = {'RESULT.json', 'disk-samples.json', 'image-pull.txt', 'slot.json'}
        if sha(manifest) != reviewed_hash or {r['path'] for r in rows} != allowed:
            raise RuntimeError('REVIEW_BINDING_DRIFT')
        for tree in (prior, local):
            if not tree.exists() or {p.relative_to(tree).as_posix() for p in tree.rglob('*') if p.is_file()} != allowed | {'ARCHIVE-MANIFEST.json'}:
                raise RuntimeError('UNREVIEWED_TRAJECTORY_FILES')
            if sha(tree / 'ARCHIVE-MANIFEST.json') != reviewed_hash:
                raise RuntimeError('LOCAL_REVIEW_DRIFT')
            for row in rows:
                if sha(tree / row['path']) != row['sha256']: raise RuntimeError('LOCAL_REVIEW_DRIFT')
        if value['status'] != 'INFRA_INVALID' or value.get('reason') != 'FROZEN_IMAGE_UNAVAILABLE' or value.get('generation_requests') is not None or value.get('usage'):
            raise RuntimeError('UNREVIEWED_INFRA_FAILURE')
    elif value['status'] != 'TERMINAL':
        raise RuntimeError('PRIOR_INFRA_SLOT_REQUIRES_ADDITIVE_REVIEW')
    return True

def execute(schedule, settings, validate, run_slot):
    # Inspect every existing archive before initiating any fresh slot.
    for slot in schedule: archived(slot, settings)
    for slot in schedule:
        validate()
        if archived(slot, settings): continue
        while shutil.disk_usage(settings['docker_root']).free < 20 * 1024**3:
            print(json.dumps({'status':'PAUSED_LOCAL_RESERVE','next_slot':slot['slot_id']}), flush=True)
            time.sleep(60)
        health = run_slot(slot, settings)
        print(json.dumps(health), flush=True)
        if health['status'] == 'INFRA_INVALID': return 2
    return 0

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--frozen-root', type=Path, required=True); ap.add_argument('--validate-only', action='store_true')
    args = ap.parse_args(); root = args.frozen_root.resolve()
    if sha(root/'FORMAL-FREEZE.json') != FREEZE: raise RuntimeError('FREEZE_DRIFT')
    sys.path.insert(0, str(root/'analysis'))
    from formal_gate import validate_freeze
    from run_transfer import run_slot
    import fcntl
    schedule_path = root/'protocol/EXECUTION-SCHEDULE.json'; settings_path = root/'protocol/FORMAL-SETTINGS.json'
    settings = json.loads(settings_path.read_text()); schedule = json.loads(schedule_path.read_text())
    with (Path(settings['local_root']).parent/'formal-execution.lock').open('a') as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX|fcntl.LOCK_NB)
        validate = lambda: validate_freeze(schedule_path, settings_path)
        validate()
        if args.validate_only:
            done = sum(archived(s, settings) for s in schedule)
            print(json.dumps({'status':'PASS','archived':done,'remaining':len(schedule)-done,'reviewed_infra':'formal-013'})); return 0
        return execute(schedule, settings, validate, run_slot)

if __name__ == '__main__': sys.exit(main())
