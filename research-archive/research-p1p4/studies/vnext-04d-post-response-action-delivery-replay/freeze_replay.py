"""Freeze and verify the private 04D replay archive and public projection."""
import argparse
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_ARCHIVE_SHA = 'd315ef171ec8eefae8c4a8861a1d092bab803f310622cec025bd37fc27715d71'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))


def public_files():
    return {p.relative_to(HERE).as_posix(): digest(p.read_bytes())
            for p in sorted(HERE.rglob('*')) if p.is_file()
            and '__pycache__' not in p.parts
            and p.relative_to(HERE).as_posix() not in ('freeze/FREEZE.json',)}


def validate(source, private_root, private_archive, results):
    assert digest(source.read_bytes()) == SOURCE_ARCHIVE_SHA
    with zipfile.ZipFile(source) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist())) == 10853
    disk = {p.relative_to(private_root).as_posix(): digest(p.read_bytes())
            for p in sorted(private_root.rglob('*')) if p.is_file()}
    with zipfile.ZipFile(private_archive) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
        archived = {n: digest(z.read(n)) for n in z.namelist()}
    assert archived == disk and len(disk) == 684
    rows = read(results / 'REPLAY-ROWS.json')
    assert len(rows) == len({r['ordinal'] for r in rows}) == 93
    assert Counter(r['stage'] for r in rows) == {'I': 44, 'M': 39, 'C': 6, 'K': 4}
    assert all(r['reconstruction_exact'] and r['ok'] for r in rows)
    assert sum(r['committed'] for r in rows) == sum(r['commit_joint_correct'] is True for r in rows) == 4
    assert not any(r['commit_joint_correct'] is False for r in rows)
    summary = read(results / 'SUMMARY.json')['overall']
    assert summary['episodes'] == summary['ok'] == 93
    assert summary['committed'] == summary['commit_joint_correct'] == summary['authority_changed'] == 4
    validation = read(results / 'VALIDATION.json')
    assert validation['status'] == 'PASS' and validation['model_calls_executed'] == 0
    assert validation['next_provider_requests'] == 0 and validation['reconstructions_exact'] == 93
    assert validation['private_archive_sha256'] == digest(private_archive.read_bytes())
    return disk, rows, validation


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source-archive', required=True, type=Path)
    parser.add_argument('--private-root', required=True, type=Path)
    parser.add_argument('--private-archive', required=True, type=Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    source, private_root, private_archive = (args.source_archive.resolve(),
        args.private_root.resolve(), args.private_archive.resolve())
    disk, rows, validation = validate(source, private_root, private_archive, HERE / 'results')
    manifest_path = HERE / 'results/EVIDENCE-MANIFEST.json'
    freeze_path = HERE / 'freeze/FREEZE.json'
    if args.verify:
        manifest = read(manifest_path)
        assert manifest['private_files'] == disk
        assert manifest['private_archive_sha256'] == digest(private_archive.read_bytes())
        freeze = read(freeze_path)
        assert freeze['public_files'] == public_files()
        assert freeze['model_calls_executed'] == 0 and freeze['04b_outcomes_modified'] is False
        print('VNEXT_04D_POST_RESPONSE_ACTION_DELIVERY_REPLAY_VERIFIED')
        return
    save(manifest_path, {'schema': 'alva.vnext04d.private-evidence-manifest.v1',
        'private_archive_name': private_archive.name,
        'private_archive_sha256': digest(private_archive.read_bytes()),
        'private_file_count': len(disk), 'private_files': disk,
        'source_04b_archive_sha256': SOURCE_ARCHIVE_SHA})
    qa = ('# VNext-04D analysis QA\n\n'
          '- Population: all 93 and only received-but-undispatched calls.\n'
          '- Exact reconstruction: 93/93; native results, records, usage, authority and workspace hashes matched.\n'
          '- Direct delivery: 93/93 returned `ok`; 39/39 mutations accepted, 6/6 checks passed, 44/44 inspections succeeded.\n'
          '- Commit endpoint: 4/4 commits succeeded and 4/4 passed the unchanged joint verifier.\n'
          '- Provider/model activity: zero new requests and zero model calls.\n'
          '- Interpretation: non-commit actions establish valid next-step delivery, not eventual task completion.\n'
          '- 04B outcomes remain immutable; 04D is counterfactual developmental replay.\n')
    (HERE / 'results/ANALYSIS-QA.md').write_text(qa, 'utf-8', newline='\n')
    save(freeze_path, {'schema': 'alva.vnext04d.post-response-action-delivery-replay.v1',
        'status': 'FROZEN_ZERO_MODEL_PASS', 'source_04c_head': '56060e7da50ef12bdb091b40de1884bfb396ead4',
        'source_04b_archive_sha256': SOURCE_ARCHIVE_SHA,
        'core_sha': validation['core_sha'], 'binary_sha256': validation['binary_sha256'],
        'population': {'received_but_undispatched_calls': 93, 'episodes': 93},
        'reconstructions_exact': 93, 'calls_delivered': 93,
        'commit_joint_correct': 4, 'model_calls_executed': 0,
        'next_provider_requests': 0, '04b_outcomes_modified': False,
        'private_archive_sha256': validation['private_archive_sha256'],
        'public_files': public_files()})
    print(json.dumps({'status': 'FROZEN_ZERO_MODEL_PASS', 'episodes': len(rows)}, sort_keys=True))


if __name__ == '__main__':
    main()
