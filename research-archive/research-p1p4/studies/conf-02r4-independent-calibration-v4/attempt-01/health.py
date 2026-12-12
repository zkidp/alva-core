"""Blind health snapshot: protocol metadata, accounting and archive integrity only."""
import collections
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path('/srv/alva/execution/conf-02r4-attempt-01')


def snapshot():
    closed = sorted((BASE / 'progress').glob('*.closed.json'))
    started = sorted((BASE / 'progress').glob('*.start.json'))
    terminal = BASE / 'EXECUTION-TERMINAL.json'
    calls = collections.Counter()
    http = collections.Counter()
    status = collections.Counter()
    tokens = dict(input=0, cached=0, output=0, total=0)
    missing_usage = []
    archive_errors = []
    for path in (BASE / 'transport').glob('*.start.json'):
        row = json.loads(path.read_bytes())
        calls[row['kind']] += 1
    for path in (BASE / 'transport').glob('*.receipt.json'):
        row = json.loads(path.read_bytes())
        http[str(row['http_status'])] += 1
    for path in (BASE / 'raw').glob('*/requests/*.response.raw.http.json'):
        receipt = json.loads(path.read_bytes())
        raw_path = path.with_name(path.name.replace('.http.json', '.json'))
        raw = raw_path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != receipt['raw_sha256']:
            archive_errors.append(str(raw_path.relative_to(BASE)))
        try:
            # Only read top-level status/usage. Never iterate output items.
            value = json.loads(raw)
            status[str(value.get('status', 'MISSING_STATUS'))] += 1
            usage = value.get('usage')
            if not isinstance(usage, dict):
                missing_usage.append(str(raw_path.relative_to(BASE)))
                continue
            for key, field in (('input', 'input_tokens'), ('output', 'output_tokens'), ('total', 'total_tokens')):
                if type(usage.get(field)) is int:
                    tokens[key] += usage[field]
            cached = (usage.get('input_tokens_details') or {}).get('cached_tokens')
            if type(cached) is int:
                tokens['cached'] += cached
        except (ValueError, AttributeError):
            status['UNPARSEABLE_TOP_LEVEL'] += 1
    for path in closed:
        slot = path.name.split('.')[0]
        root = BASE / 'raw' / slot
        manifest = json.loads((root / 'ARCHIVE-MANIFEST.json').read_bytes())
        for name, expected in manifest['files'].items():
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                archive_errors.append(f'{slot}/{name}')
    return {'time': datetime.now(timezone.utc).isoformat(), 'scheduled': 480,
            'disposed': len(closed), 'started': len(started), 'not_started': 480-len(started),
            'calls': dict(calls), 'http': dict(http), 'provider_statuses': dict(status),
            'provider_tokens': tokens, 'missing_usage_receipts': missing_usage,
            'archive_errors': archive_errors,
            'execution_terminal': json.loads(terminal.read_bytes()) if terminal.exists() else None,
            'scientific_results_inspected': False}


if __name__ == '__main__':
    print(json.dumps(snapshot()))
