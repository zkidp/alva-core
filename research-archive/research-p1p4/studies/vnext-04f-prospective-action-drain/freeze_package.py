"""Seal and verify the 04F pre-execution package."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE_HEAD = 'a8cc3f7329c7c34c23a9f2f0e73c39d4e022f969'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write((json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode())


def package_files():
    return {p.relative_to(HERE).as_posix(): digest(p.read_bytes())
            for p in sorted(HERE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts
            and p.relative_to(HERE).as_posix() != 'freeze/PACKAGE-FREEZE.json'}


def checks():
    schedule = read(HERE / 'freeze/SCHEDULE.json')
    bindings = read(HERE / 'freeze/REQUEST-BINDINGS.json')
    preflight = read(HERE / 'freeze/ZERO-MODEL-PREFLIGHT.json')
    assert len(schedule) == len(bindings) == 192
    assert [r['ordinal'] for r in schedule] == list(range(1, 193))
    assert all(a['ordinal'] == b['ordinal'] and a['policy'] == b['policy']
               and a['case_id'] == b['case_id'] for a, b in zip(schedule, bindings))
    assert len({r['case_id'] for r in schedule}) == 96
    assert preflight['status'] == 'PASS' and preflight['model_calls_executed'] == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    checks()
    if args.verify:
        freeze = read(HERE / 'freeze/PACKAGE-FREEZE.json')
        assert freeze['files'] == package_files()
        assert freeze['base_head'] == BASE_HEAD and freeze['model_execution'] == 'NOT_STARTED'
        print('VNEXT_04F_PRE_EXECUTION_PACKAGE_VERIFIED')
        return
    completed = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', 'test_freeze.py'],
        cwd=HERE, capture_output=True, text=True, encoding='utf-8')
    assert completed.returncode == 0
    save(HERE / 'freeze/TEST-RESULT.json', {'status': 'PASS', 'tests': 4,
        'exit_code': completed.returncode, 'stdout': completed.stdout,
        'stderr': completed.stderr, 'model_calls_executed': 0})
    save(HERE / 'freeze/PACKAGE-FREEZE.json', {'schema': 'alva.vnext04f.pre-execution-freeze.v1',
        'status': 'FROZEN_ZERO_MODEL_PASS', 'base_head': BASE_HEAD,
        'population': {'cases': 96, 'policies': 2, 'episodes': 192},
        'primary': 'final_joint_correctness_task_paired',
        'model_execution': 'NOT_STARTED', 'model_calls_executed': 0,
        'core_changes': False, 'context_changes': False,
        'budget_formula_changes': False, 'snapshot_surface': False,
        'files': package_files()})
    print(json.dumps({'status': 'FROZEN_ZERO_MODEL_PASS', 'episodes': 192}, sort_keys=True))


if __name__ == '__main__':
    main()
