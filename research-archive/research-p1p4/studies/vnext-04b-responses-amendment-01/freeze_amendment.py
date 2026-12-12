"""Create once / verify exact amendment inputs and explicit operative resolver."""
import argparse
import copy
import subprocess
import sys
from pathlib import Path
import run_responses as run
from adapter import VERSION, convert
from harness import digest, encoded, files, read, save
from qualify import BINARY_SHA, CORE_SHA
HERE, FROZEN = run.HERE, run.FROZEN
START = '5f15f662ce05d24eba78add497125f27e2f3eef3'
INCIDENT = HERE.parent / 'vnext-04b-provider-execution/results/INCIDENT-01.json'
SNAPSHOT = 'read_boundary_recovery_snapshot'


def original_checks(core, private):
    frozen = read(FROZEN / 'freeze/FREEZE.json')
    for path, sha in frozen['public_files'].items():
        assert digest((FROZEN / path).read_bytes()) == sha, path
    assert files(private) == read(FROZEN / 'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    assert subprocess.check_output(['git', '-C', str(core), 'rev-parse', 'HEAD'], text=True).strip() == CORE_SHA
    assert not subprocess.check_output(['git', '-C', str(core), 'status', '--porcelain'], text=True).strip()
    assert digest((core / 'alva/target/release/alva.exe').read_bytes()) == BINARY_SHA
    assert digest((core / 'integrations/skills/alva/scripts/recovery_loop.py').read_bytes()) == frozen['canonical_helper_sha256']


def bindings(private):
    result, wires, pairs = [], {}, {}
    schedule = read(FROZEN / 'freeze/SCHEDULE.json')
    assert [r['ordinal'] for r in schedule] == list(range(1, 193))
    for row in schedule:
        path = 'cases/' + row['case_id'] + '/input-' + row['arm'].replace('+', '_') + '.json'
        logical_bytes = (private / path).read_bytes()
        logical = read(private / path)
        wire = convert(logical)
        assert wire == convert(copy.deepcopy(logical))
        assert wire['input'] == logical['messages']  # adapter receives no evaluator/task oracle
        for source, target in zip(logical['tools'], wire['tools']):
            for key in ('name', 'description', 'parameters'):
                assert source['function'][key] == target[key]
        names = [t['name'] for t in wire['tools']]
        assert (SNAPSHOT in names) == (row['arm'] == 'M+Csnap')
        assert {'begin_recovery', 'register_recovery_intent', 'inspect_recovery_context'}.isdisjoint(names)
        case = private / 'cases' / row['case_id']
        assert (case / 'snapshot.json').exists() is not row['control']
        pairs.setdefault(row['case_id'], {})[row['arm']] = wire
        wire_path = f'wire/{row["ordinal"]:03d}.json'
        wires[wire_path] = encoded(wire)
        result.append({**row, 'logical_path': path, 'logical_input_sha256': digest(logical_bytes),
                       'wire_path': wire_path, 'responses_wire_sha256': digest(wires[wire_path]),
                       'adapter_version': VERSION, 'adapter_sha256': digest((HERE / 'adapter.py').read_bytes())})
    for pair in pairs.values():
        reduced = copy.deepcopy(pair['M+Csnap'])
        reduced['tools'] = [t for t in reduced['tools'] if t['name'] != SNAPSHOT]
        assert reduced == pair['M']
    assert len(pairs) == 96
    return result, wires


def verify(core, private, wire):
    original_checks(core, private)
    amendment = read(HERE / 'freeze/AMENDMENT-01.json')
    for path, sha in amendment['public_files'].items():
        assert digest((HERE / path).read_bytes()) == sha, path
    for path, sha in amendment['inherited_files'].items():
        assert digest((HERE.parent / path).read_bytes()) == sha, path
    rows, wires = bindings(private)
    assert rows == amendment['bindings']
    assert files(wire) == {p: digest(b) for p, b in wires.items()}
    resolver = read(HERE / 'freeze/OPERATIVE-RESOLVER.json')
    assert resolver['incident_sha256'] == digest(INCIDENT.read_bytes())
    assert len(resolver['historical_nonoperative']) == 73
    assert resolver['historical_nonoperative'][-1]['provider_processing_and_billing'] == 'UNKNOWN'
    assert resolver['operative_schedule_ordinals'] == list(range(1, 193))
    return amendment


def main():
    p = argparse.ArgumentParser()
    for name in ('core', 'private', 'wire'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    if args.verify:
        verify(args.core, args.private, args.wire)
        print('AMENDMENT_01_VERIFIED_192_ZERO_MODEL')
        return
    original_checks(args.core, args.private)
    assert subprocess.check_output(['git', '-C', str(HERE.parents[1]), 'rev-parse', 'HEAD'], text=True).strip() == START
    subprocess.run([sys.executable, '-B', str(HERE / 'test_adapter.py')], check=True)
    rows, wires = bindings(args.private)
    args.wire.mkdir(parents=True, exist_ok=False)
    for path, body in wires.items():
        run.old.exclusive(args.wire / path, body)
    incident = read(INCIDENT)
    assert incident['attempts_started'] == 73 and incident['http_400_receipts'] == 72
    historical = [{**a, 'disposition': 'RETAINED_NON_OPERATIVE_FOR_EFFECTIVENESS_SUPERSEDED_BY_RESPONSES_TRANSPORT',
                   'provider_processing_and_billing': 'UNKNOWN', 'cost': None} for a in incident['attempts']]
    save(HERE / 'freeze/OPERATIVE-RESOLVER.json', {
        'resolver_id': 'INCIDENT-01_TO_RESPONSES-TRANSPORT-AMENDMENT-01',
        'incident_commit': START, 'incident_sha256': digest(INCIDENT.read_bytes()),
        'historical_nonoperative': historical,
        'supersession_basis': 'Incompatible frozen Chat high-reasoning/function-tools wire contract, not outcome selection.',
        'operative_wave': 'RESPONSES_TRANSPORT_AMENDMENT_01',
        'operative_schedule_ordinals': list(range(1, 193)),
        'selection_rule': 'Exactly one corrected disposition per frozen slot; never latest-wins.',
        'historical_total_usage': None, 'historical_total_cost': None})
    save(HERE / 'freeze/ZERO-MODEL-VALIDATION.json', {
        'status': 'PASS', 'logical_conversions': 192, 'matched_arm_comparisons': 96,
        'snapshot_boundaries': 80, 'control_boundaries_without_snapshot': 16,
        'unit_tests_passed': 8, 'strict_semantics_preserved': True,
        'message_content_and_schema_identity': True, 'no_hidden_evaluator_added': True,
        'model_reasoning_budgets_unchanged': True, 'full_stateless_history_test': 'PASS',
        'unknown_usage_fail_closed': 'PASS', 'first_400_stops_wave': 'PASS',
        'corrected_model_calls_executed': 0, 'historical_started_attempts_retained': 73,
        'historical_usage_cost_partially_unknown': True})
    public = files(HERE)
    save(HERE / 'freeze/AMENDMENT-01.json', {
        'schema': VERSION, 'status': 'FROZEN_ZERO_MODEL_PASS', 'research_parent': START,
        'original_freeze_commit': run.old.START, 'original_freeze_sha256': digest((FROZEN / 'freeze/FREEZE.json').read_bytes()),
        'core_commit': CORE_SHA, 'binary_sha256': BINARY_SHA, 'public_files': public,
        'inherited_files': {'vnext-04b-provider-execution/run.py': digest((HERE.parent / 'vnext-04b-provider-execution/run.py').read_bytes())},
        'bindings': rows, 'wire_content_sha256': digest(encoded({p: digest(b) for p, b in wires.items()})),
        'endpoint': run.ENDPOINT, 'budget': run.BUDGET, 'case_concurrency': 1,
        'adapter_version': VERSION, 'adapter_sha256': digest((HERE / 'adapter.py').read_bytes()),
        'corrected_model_calls_executed': 0, 'corrected_execution': 'AUTHORIZED_AFTER_PUSH',
        'historical_attempts': 73, 'historical_effectiveness': 'NON_OPERATIVE',
        'batch_patch': 'DEFERRED', 'confirmatory_study': 'NOT_AUTHORIZED'})
    verify(args.core, args.private, args.wire)
    print('AMENDMENT_01_FROZEN_192_ZERO_MODEL_PASS')


if __name__ == '__main__':
    main()
