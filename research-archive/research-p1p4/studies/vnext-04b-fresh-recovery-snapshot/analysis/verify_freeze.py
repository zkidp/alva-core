"""Read-only seal verification. Does not regenerate tasks or run a model."""
import argparse
import collections
import json
import sys
import zipfile
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from harness import digest,encoded,files,read


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--private',type=Path)
    parser.add_argument('--archive',type=Path);args=parser.parse_args()
    study=Path(__file__).resolve().parents[1]
    freeze=read(study/'freeze/FREEZE.json')
    for name,sha in freeze['public_files'].items():
        assert digest((study/name).read_bytes())==sha,name
    actual=set(files(study))-{'freeze/FREEZE.json'}
    assert actual==set(freeze['public_files'])
    assert digest(encoded(freeze['public_files']))==freeze['public_content_sha256']
    inventory=read(study/'freeze/PRIVATE-FILE-MANIFEST.json')
    assert digest(encoded(inventory['files']))==freeze['private_content_sha256']
    assert inventory['file_count']==len(inventory['files'])==freeze['private_file_count']
    boundaries=read(study/'freeze/BOUNDARY-SNAPSHOT-MANIFEST.json')['cases']
    assert len(boundaries)==96 and len({b['case_id'] for b in boundaries})==96
    assert len({b['task_id'] for b in boundaries})==48
    assert collections.Counter(b['family'] for b in boundaries)=={f'F{i}':16 for i in range(1,7)}
    assert sum(b['snapshot_sha256'] is not None for b in boundaries)==80
    assert sum(b['control'] for b in boundaries)==16
    schedule=read(study/'freeze/SCHEDULE.json')
    assert len(schedule)==192 and [s['ordinal'] for s in schedule]==list(range(1,193))
    assert collections.Counter((s['case_id'],s['arm']) for s in schedule)=={(b['case_id'],a):1 for b in boundaries for a in ('M','M+Csnap')}
    assert freeze['model_calls_executed']==0 and freeze['model_execution']=='NOT_STARTED'
    if args.private:
        assert files(args.private)==inventory['files'],'private inventory mismatch'
        for b in boundaries:
            folder=args.private/'cases'/b['case_id']
            left,right=read(folder/'input-M.json'),read(folder/'input-M_Csnap.json')
            assert left['messages']==right['messages']
            assert left['tools']==right['tools'][:-1]
            if b['snapshot_sha256']:
                assert digest((folder/'snapshot.json').read_bytes())==b['snapshot_sha256']
                context=read(folder/'snapshot.json')['native_response']['result']
                assert context['current_revision']==b['boundary_authority']['revision']
                assert context['original_obligations']==context['preserved_obligations']==context['unresolved_obligations']
                assert context['validation_state']=='unknown'
            else:
                assert not (folder/'snapshot.json').exists()
    if args.archive:
        assert digest(args.archive.read_bytes())==freeze['private_archive_sha256']
        with zipfile.ZipFile(args.archive) as z:
            assert len(z.namelist())==len(set(z.namelist()))==len(inventory['files'])
            assert {name:digest(z.read(name)) for name in z.namelist()}==inventory['files']
    print(json.dumps({'status':'PASS','public_files':len(freeze['public_files'])+1,
                      'private_files_verified':len(inventory['files']) if args.private else None,
                      'archive_verified':bool(args.archive),'tasks':48,'cases':96,'snapshots':80,
                      'controls':16,'planned_episodes':192,'model_calls_executed':0,
                      'model_execution':'NOT_STARTED'}))


if __name__=='__main__':main()
