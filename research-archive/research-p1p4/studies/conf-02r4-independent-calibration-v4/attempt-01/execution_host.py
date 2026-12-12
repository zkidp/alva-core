"""Operational orchestration only. Calls the unmodified, hash-verified IR07 runner.

No scientific results are printed or analyzed. Post-terminal raw archives stay
private. The provider subclass only records transport counts/status and delegates
requests unchanged. Credentials are read from stdin into memory, never a file.
"""
import argparse
import collections
import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path('/srv/alva/execution/conf-02r4-attempt-01')
FROZEN = BASE / 'frozen'
PRIVATE = Path('/srv/alva/execution/conf-02r3-ir07-v4/private')
BINARY = Path('/srv/alva/evidence/ss2-execution-prep/g1/bin/alva')
AGGREGATE = 'c750bfc7fcb5f4a418fb039e2bca4ba133beeb59ab254aea7bd3f3815bf97613'
SCHEDULE = '0827211d95d29eb3f0830986d45a9a7aec9a6cd4302092b836398b4ccd9d7c90'
SPEC = '0fe95a98c662cc2e278a8eef70604e999c3e8571a6b2659897aa02893f4b1438'


def cb(v):
    return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(cb(value) + b'\n')


def check_preflight():
    contract = json.loads((FROZEN / 'EXECUTION-CONTRACT-V4-MANIFEST.json').read_bytes())
    checks = {}
    hashes = {}
    for group in ('implementation_sha256', 'artifact_sha256'):
        for name, expected in contract[group].items():
            actual = sha((FROZEN / name).read_bytes())
            hashes[name] = {'expected': expected, 'actual': actual}
            checks['hash:' + name] = actual == expected
    spec = json.loads((FROZEN / 'CALIBRATION-V4-EXECUTION-SPEC.json').read_bytes())
    checks['execution_spec'] = sha((FROZEN / 'CALIBRATION-V4-EXECUTION-SPEC.json').read_bytes()) == SPEC
    checks['schedule'] = sha(cb(spec['schedule'])) == SCHEDULE
    checks['slot_order'] = [r['slot'] for r in spec['schedule']] == list(range(1, 481))
    counts = collections.Counter((r['template_id'], r['arm']) for r in spec['schedule'])
    checks['schedule_balance'] = len(counts) == 24 and set(counts.values()) == {20}
    manifest = json.loads((PRIVATE / 'PRIVATE-MANIFEST.json').read_bytes())
    recomputed = dict(manifest)
    recomputed.pop('aggregate_private_manifest_sha256')
    checks['private_aggregate'] = sha(cb(recomputed)) == manifest['aggregate_private_manifest_sha256'] == AGGREGATE
    checks['private_builder'] = sha((PRIVATE / 'private_pool_builder.py').read_bytes()) == contract['private_builder_sha256']
    packages = {}
    for row in manifest['packages']:
        p = json.loads((PRIVATE / 'packages' / (row['template_id'] + '.json')).read_bytes())
        base = dict(p)
        base.pop('aggregate_package_sha256')
        checks['package:' + row['template_id']] = sha(cb(base)) == p['aggregate_package_sha256'] == row['aggregate_package_sha256']
        for name, expected in row['component_sha256'].items():
            checks['component:' + row['template_id'] + ':' + name] = sha(cb(p[name])) == expected == p['component_sha256'][name]
        checks['namespace:' + row['template_id']] = p['namespace'] == 'ALVA-CONF-CALIBRATION-V4'
        packages[p['template_id']] = p
    checks['eight_packages'] = len(packages) == len(list((PRIVATE / 'packages').glob('*.json'))) == 8
    checks['schedule_package_identity'] = {r['template_id'] for r in spec['schedule']} == set(packages)
    checks['binary_sha'] = sha(BINARY.read_bytes()) == contract['core_binary_sha256']
    version = subprocess.check_output([str(BINARY), '--version'], text=True).strip()
    checks['binary_version'] = version == spec['core_binary_version']
    mapping = json.loads((FROZEN / 'PROVIDER-STATUS-MAPPING.json').read_bytes())
    checks['clarified_terminal'] = mapping['mappings']['incomplete']['terminal'] == 'MODEL_RESPONSE_INCOMPLETE'
    checks['fresh_attempt_no_raw'] = not (BASE / 'raw').exists()
    result = {'status': 'PASS' if all(checks.values()) else 'HOLD_CONF_02R4_PREFLIGHT',
              'checks': checks, 'hashes': hashes, 'binary_version': version,
              'private_aggregate': AGGREGATE, 'schedule': SCHEDULE, 'time': now(),
              'environment': {'python': platform.python_version(), 'platform': platform.platform(),
                              'host': platform.node(), 'execution': 'Linux native; frozen binary'},
              'environment_lock_in_ir07_manifest': False,
              'provider_calls': 0, 'scientific_outcomes_inspected': 0}
    return result, spec, packages


def run(key, preflight, spec, packages):
    sys.path.insert(0, str(FROZEN / 'implementation'))
    from run_calibration import Provider, execute_slot
    from session_runner import write_once
    calls = {'input_token_calls': 0, 'generation_requests': 0}

    class AccountedProvider(Provider):
        def post(self, url, body, timeout):
            field = 'input_token_calls' if url.endswith('/input_tokens') else 'generation_requests'
            calls[field] += 1
            path = BASE / 'transport' / f'{sum(calls.values()):06d}'
            write(path.with_suffix('.start.json'), {'slot': self.slot, 'kind': field,
                  'ordinal': calls[field], 'request_sha256': sha(cb(body)), 'time': now()})
            status, raw, request_id = super().post(url, body, timeout)
            write(path.with_suffix('.receipt.json'), {'slot': self.slot, 'kind': field,
                  'http_status': status, 'request_id': request_id, 'body_sha256': sha(raw),
                  'body_bytes': len(raw), 'time': now()})
            return status, raw, request_id

    provider = AccountedProvider(key)
    raw = BASE / 'raw'
    raw.mkdir(exist_ok=False)
    completed = 0
    for row in spec['schedule']:
        provider.slot = row['slot']
        write(BASE / 'progress' / f'{row["slot"]:03d}.start.json', {'slot': row['slot'], 'time': now()})
        try:
            # Return value contains scientific scoring; never print or inspect it here.
            execute_slot(packages[row['template_id']], row, BINARY, raw, provider)
            archive = raw / f'{row["slot"]:03d}'
            manifest = json.loads((archive / 'ARCHIVE-MANIFEST.json').read_bytes())
            if any(sha((archive / name).read_bytes()) != h for name, h in manifest['files'].items()):
                raise RuntimeError('ARCHIVE_HASH_MISMATCH')
            completed += 1
            write(BASE / 'progress' / f'{row["slot"]:03d}.closed.json', {'slot': row['slot'],
                  'disposed': completed, 'archive_integrity': 'PASS', 'calls': dict(calls), 'time': now()})
        except Exception as exc:
            # Only protocol/runtime error classes, never task results or credentials.
            write(BASE / 'EXECUTION-TERMINAL.json', {'status': 'HOLD_CONF_02R4_EXECUTION',
                  'slot': row['slot'], 'disposed': completed, 'error_type': type(exc).__name__,
                  'calls': dict(calls), 'retry_count': 0, 'time': now()})
            print(json.dumps({'status': 'HOLD', 'slot': row['slot'], 'error_type': type(exc).__name__}), flush=True)
            return
    write(BASE / 'EXECUTION-TERMINAL.json', {'status': 'ALL_480_CLOSED', 'disposed': completed,
          'calls': calls, 'retry_count': 0, 'time': now()})
    print('ALL_480_CLOSED', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', action='store_true')
    a = parser.parse_args()
    os.umask(0o077)
    result, spec, packages = check_preflight()
    if not a.start:
        print(json.dumps(result))
        sys.exit(0 if result['status'] == 'PASS' else 2)
    key = sys.stdin.readline().strip()
    result['credential_present'] = bool(key)
    result['credential_source'] = 'External local secret via encrypted SSH stdin; memory only'
    result['credential_persisted'] = False
    result['credential_validity'] = 'First frozen input-token request is authoritative; no extra probe'
    write(BASE / 'PREFLIGHT-VALIDATION.json', result)
    if result['status'] != 'PASS' or not key:
        raise SystemExit('HOLD_CONF_02R4_PREFLIGHT')
    # Detach with credential only in process memory; never a command-line argument.
    pid = os.fork()
    if pid:
        print(json.dumps({'pid': pid, 'state': 'LAUNCHED'}), flush=True)
        sys.exit(0)
    os.setsid()
    log = os.open(str(BASE / 'run.log'), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    null = os.open('/dev/null', os.O_RDONLY)
    os.dup2(null, 0)
    os.dup2(log, 1)
    os.dup2(log, 2)
    try:
        run(key, result, spec, packages)
    finally:
        key = None
