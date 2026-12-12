"""Offline binding preflight; no provider imports, calls, or scientific data reads."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = HERE.parent / 'conf-02r3-ir07-provider-lifecycle-v4-freeze'
START = 'd1feceb57a74f4fe8c9585798e49d2b14084a13f'
EXPECTED_SPEC = '0fe95a98c662cc2e278a8eef70604e999c3e8571a6b2659897aa02893f4b1438'
EXPECTED_SCHEDULE = '0827211d95d29eb3f0830986d45a9a7aec9a6cd4302092b836398b4ccd9d7c90'
EXPECTED_AGGREGATE = 'c750bfc7fcb5f4a418fb039e2bca4ba133beeb59ab254aea7bd3f3815bf97613'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    return json.loads((FROZEN / name).read_bytes())


def write(name, value):
    with (HERE / name).open('xb') as stream:
        stream.write((json.dumps(value, indent=2, sort_keys=True) + '\n').encode())


def main():
    contract = read('EXECUTION-CONTRACT-V4-MANIFEST.json')
    spec = read('CALIBRATION-V4-EXECUTION-SPEC.json')
    validation = read('VALIDATION.json')
    mapping = read('PROVIDER-STATUS-MAPPING.json')
    hashes = {}
    for group in ('implementation_sha256', 'artifact_sha256'):
        for path, expected in contract[group].items():
            actual = digest((FROZEN / path).read_bytes())
            hashes[path] = {'expected': expected, 'observed': actual, 'match': actual == expected}
    schedule_hash = digest(json.dumps(spec['schedule'], sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode())
    source = (FROZEN / 'implementation/run_calibration.py').read_text()
    tree = ast.parse(source)
    execute = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'execute_slot')
    assignments = [n for n in ast.walk(execute) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'terminal' for t in n.targets)
                   and isinstance(n.value, ast.Constant) and n.value.value == 'MODEL_RESPONSE_INCOMPLETE']
    assert len(assignments) == 1, 'Cannot establish terminal contract from frozen source'
    checks = {
        'start_is_ancestor': subprocess.run(['git', 'merge-base', '--is-ancestor', START, 'HEAD'], cwd=ROOT).returncode == 0,
        'ir07_record_pass': validation['status'] == 'CONF_02R3_PROVIDER_LIFECYCLE_AMENDMENT_V4_FROZEN_PASS' and all(validation['checks'].values()),
        'all_local_frozen_hashes_match': all(r['match'] for r in hashes.values()),
        'execution_spec_hash_match': digest((FROZEN / 'CALIBRATION-V4-EXECUTION-SPEC.json').read_bytes()) == EXPECTED_SPEC,
        'schedule_hash_match': schedule_hash == EXPECTED_SCHEDULE,
        'schedule_480': len(spec['schedule']) == 480,
        'public_manifest_aggregate_binding_match': read('CALIBRATION-V4-MANIFEST.json')['aggregate_private_manifest_sha256'] == EXPECTED_AGGREGATE,
        'terminal_reason_contract_matches_execution_instruction': False,
    }
    discrepancy = {
        'id': 'INCOMPLETE_TERMINAL_REASON_CONTRACT_MISMATCH',
        'requested_terminal': 'MODEL_RESPONSE_INCOMPLETE_<reason>',
        'frozen_mapping_terminal': mapping['mappings']['incomplete']['terminal'],
        'frozen_runner_terminal': assignments[0].value.value,
        'runner_line': assignments[0].lineno,
        'reason_retained_separately': True,
        'reason_field': 'requests/<ordinal>.response.lifecycle.json:incomplete_reason',
        'scope': 'Terminal representation mismatch; no inference about scientific outcomes or provider behavior.',
        'resolution_not_applied': 'Clarify that frozen generic terminal plus separate reason is operative, or prospectively change the frozen terminal contract. No in-place edit in this node.',
    }
    counts = {'scheduled': 480, 'disposed': 0, 'scientifically_evaluable': 0,
              'infrastructure_invalid_slots': 0, 'not_started': 480,
              'input_token_calls': 0, 'generation_requests': 0, 'retry_count': 0,
              'provider_input_tokens': 0, 'provider_cached_input_tokens': 0,
              'provider_output_tokens': 0, 'provider_total_tokens': 0,
              'missing_usage_receipts': 0}
    deferred = ['server private package bytes and aggregate', 'server binary/version',
                'server implementation deployment hashes', 'execution environment', 'external credential availability']
    write('PREFLIGHT-VALIDATION.json', {'status': 'HOLD_CONF_02R4_PREFLIGHT', 'checks': checks,
          'local_hash_checks': hashes, 'blocker': discrepancy, 'not_checked_after_stop': deferred,
          'scientific_outcomes_accessed': 0, 'provider_calls': 0})
    write('INFRASTRUCTURE-INCIDENTS.json', {'status': 'PREFLIGHT_CONTRACT_HOLD',
          'incidents': [discrepancy], 'calibration_slot_incidents': [], 'in_place_repair': False})
    write('CALIBRATION-SLOT-RESULTS.json', {'status': 'NOT_EXECUTED_PREFLIGHT_HOLD',
          'counts': counts, 'slot_results': [], 'not_started_slot_range': [1, 480]})
    write('CALIBRATION-RAW-MANIFEST.json', {'status': 'NOT_CREATED_NO_REQUESTS',
          'archives': [], 'files': {}, 'aggregate_sha256': None})
    for name in ('CTRL-TEMPLATE-METRICS.json', 'THREE-ARM-CALIBRATION-CELLS.json',
                 'ELIGIBILITY-HEADROOM.json', 'THRESHOLD-GRID-EVALUATION.json'):
        write(name, {'status': 'NOT_DERIVED_PREFLIGHT_HOLD', 'records': [],
                     'scientific_outcomes_inspected': 0})
    write('CALIBRATION-VALIDATION.json', {'status': 'NOT_EXECUTED_PREFLIGHT_HOLD', 'counts': counts})
    write('CONF-03-INPUT-FREEZE.json', {'status': 'NOT_CREATED_CALIBRATION_NOT_EXECUTED',
          'authorized_for_conf03': False, 'input_freeze_sha256': None})
    write('VALIDATION.json', {'status': 'HOLD_CONF_02R4_PREFLIGHT', 'start_commit': START,
          'blocker': discrepancy['id'], 'counts': counts,
          'historical_evidence_modified': False, 'v4_pool_modified': False,
          'v4_schedule_modified': False, 'core_modified': False, 'saner_modified': False,
          'private_paper_modified': False, 'secret_accessed': False,
          'secret_committed': False, 'secret_newly_persisted': False,
          'v2_v3_scientific_trajectories_accessed': False,
          'not_checked_after_stop': deferred})
    print(json.dumps({'status': 'HOLD_CONF_02R4_PREFLIGHT', 'checks': checks,
                      'blocker': discrepancy, 'counts': counts}))


if __name__ == '__main__':
    main()
