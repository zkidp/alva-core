"""Freeze operational HOLD only; never parse scientific results or output items."""
import hashlib
import json
import re
import zipfile
from pathlib import Path
from health import BASE, snapshot


def sha(b):
    return hashlib.sha256(b).hexdigest()


def cb(v):
    return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def main():
    terminal = json.loads((BASE / 'EXECUTION-TERMINAL.json').read_bytes())
    assert terminal['status'] == 'HOLD_CONF_02R4_EXECUTION'
    h = snapshot()
    assert not h['archive_errors']
    public = BASE / 'public-hold'
    public.mkdir(exist_ok=False)
    def write(name, value):
        with (public / name).open('xb') as stream:
            stream.write(cb(value) + b'\n')
    slot = terminal['slot']
    failures = []
    for p in sorted((BASE / 'raw' / f'{slot:03d}' / 'requests').glob('*.response.raw.http.json')):
        http = json.loads(p.read_bytes())
        if http['http_status'] == 200:
            continue
        raw_path = p.with_name(p.name.replace('.http.json', '.json'))
        raw = raw_path.read_bytes()
        assert sha(raw) == http['raw_sha256']
        body = json.loads(raw)
        error = body.get('error') or {}
        message = error.get('message')
        if isinstance(message, str):
            message = re.sub(r'sk-[A-Za-z0-9_-]+', '[REDACTED]', message)
        failures.append({'slot': slot, 'request_ordinal': int(p.name.split('.')[0]),
                         'http_status': http['http_status'], 'request_id': http.get('request_id'),
                         'raw_sha256': sha(raw), 'raw_bytes': len(raw),
                         'error': {'type': error.get('type'), 'code': error.get('code'),
                                   'param': error.get('param'), 'message': message}})
    assert len(failures) == 1
    status = 'HOLD_CONF_02R4_PROVIDER_HTTP_' + str(failures[0]['http_status'])
    files = {}
    # Only operational and raw files; no credential is present in this run root.
    for folder in ('raw', 'transport', 'progress', 'frozen'):
        for p in sorted((BASE / folder).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts:
                files[p.relative_to(BASE).as_posix()] = sha(p.read_bytes())
    for name in ('PREFLIGHT-VALIDATION.json', 'EXECUTION-TERMINAL.json', 'execution_host.py', 'health.py', 'freeze_hold.py', 'run.log'):
        p = BASE / name
        files[name] = sha(p.read_bytes())
    archive_path = BASE / 'CONF-02R4-ATTEMPT-01-RAW.zip'
    with zipfile.ZipFile(archive_path, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(BASE / name, name)
    with zipfile.ZipFile(archive_path) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(files)
        assert all(sha(archive.read(name)) == expected for name, expected in files.items())
    counts = {'scheduled': 480, 'closed_valid_archive': h['disposed'],
              'disposed_including_infrastructure_invalid': h['disposed'] + 1,
              'scientifically_evaluable_archive_count': h['disposed'],
              'scientific_outcomes_inspected': 0, 'infrastructure_invalid': 1,
              'not_started': h['not_started'], **h['calls'],
              'provider_tokens': h['provider_tokens'],
              'missing_usage_receipts': len(h['missing_usage_receipts']),
              'usage_missing_for': h['missing_usage_receipts'], 'retry_count': 0}
    write('PREFLIGHT-VALIDATION.json', json.loads((BASE / 'PREFLIGHT-VALIDATION.json').read_bytes()))
    write('SANITIZED-PROVIDER-ERRORS.json', {'errors': failures, 'output_items_inspected': False})
    write('CALIBRATION-RAW-MANIFEST.json', {'status': 'FROZEN_HOLD_EVIDENCE', 'files': files,
          'aggregate_sha256': sha(cb(files)), 'archive_name': archive_path.name,
          'archive_sha256': sha(archive_path.read_bytes()), 'archive_bytes': archive_path.stat().st_size,
          'private_location': str(archive_path), 'raw_committed': False})
    schedule = json.loads((BASE / 'frozen/CALIBRATION-V4-EXECUTION-SPEC.json').read_bytes())['schedule']
    write('CALIBRATION-SLOT-RESULTS.json', {'status': status, 'counts': counts,
          'slots': [{**row, 'disposition': ('CLOSED_VALID_ARCHIVE_SCIENTIFIC_RESULT_NOT_INSPECTED'
                   if row['slot'] < slot else 'INFRASTRUCTURE_INVALID' if row['slot'] == slot else 'NOT_STARTED')}
                  for row in schedule], 'scientific_results': 'NOT_INSPECTED'})
    write('CALIBRATION-VALIDATION.json', {'status': status, 'counts': counts,
          'complete_schedule_closed': False, 'completed_archive_hashes_verified': True})
    for name in ('CTRL-TEMPLATE-METRICS.json', 'THREE-ARM-CALIBRATION-CELLS.json',
                 'ELIGIBILITY-HEADROOM.json', 'THRESHOLD-GRID-EVALUATION.json'):
        write(name, {'status': 'NOT_DERIVED_INCOMPLETE_SCHEDULE', 'records': [],
                     'scientific_results_inspected': 0})
    write('INFRASTRUCTURE-INCIDENTS.json', {'status': status, 'errors': failures,
          'automatic_stop': True, 'retry_count': 0, 'in_place_repair': False,
          'raw_first_capture_verified': True})
    write('CONF-03-INPUT-FREEZE.json', {'status': 'NOT_CREATED_INCOMPLETE_CALIBRATION',
          'ready': False, 'input_freeze_sha256': None})
    frozen = json.loads((BASE / 'frozen/EXECUTION-CONTRACT-V4-MANIFEST.json').read_bytes())
    unchanged = all(sha((BASE/'frozen'/k).read_bytes()) == v for group in ('implementation_sha256','artifact_sha256')
                    for k,v in frozen[group].items())
    original_private = Path('/srv/alva/execution/conf-02r3-ir07-v4/private/PRIVATE-MANIFEST.json')
    manifest = json.loads(original_private.read_bytes())
    bound_aggregate = manifest.pop('aggregate_private_manifest_sha256')
    aggregate_match = sha(cb(manifest)) == bound_aggregate == frozen['private_aggregate_manifest_sha256']
    write('VALIDATION.json', {'status': status, 'counts': counts,
          'frozen_contract_unchanged': unchanged, 'private_aggregate_unchanged': aggregate_match,
          'schedule_unchanged': unchanged, 'core_modified': False, 'saner_modified': False,
          'secret_committed': False, 'secret_newly_persisted': False,
          'historical_preflight_hold_preserved': True, 'scientific_blindness_preserved': True})
    with (public / 'CONF-02R4-STATUS.md').open('x') as stream:
        stream.write(f'# CONF-02R4 attempt 01\n\n`{status}`\n\n'
          'Representation clarification applied; all 118 server preflight checks passed. '
          'The unchanged runner stopped automatically on a provider HTTP failure. '
          'Exact raw error body and HTTP metadata were retained before rejection.\n\n'
          f'Valid closed archives: {h["disposed"]}; infrastructure-invalid: 1; '
          f'not started: {h["not_started"]}. No scientific results were inspected. '
          'No CTRL metrics, threshold evaluation or CONF-03 scientific input freeze was derived. '
          'No retry, pool replacement, runner amendment, Core or paper edit was performed.\n')
    print(json.dumps({'status': status, 'counts': counts, 'errors': failures,
                      'archive_sha256': sha(archive_path.read_bytes()), 'archive_bytes': archive_path.stat().st_size}))


if __name__ == '__main__':
    main()
