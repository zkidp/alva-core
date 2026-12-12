"""Build every frozen-input boundary; retain failures, never replace tasks.

Usage: python -B qualify.py --core CORE --private PRIVATE --universe JSON
All generated files use exclusive creation. Invoke only in a new private run.
"""
import argparse
import copy
import importlib.util
import json
import shutil
import sys
import traceback
from pathlib import Path
sys.dont_write_bytecode = True
from harness import Agent, NATIVE_TOOLS, HOST_SNAPSHOT_TOOL, SnapshotReader
from harness import apply_plan, authority, digest, encoded, files, graph, read, save
from analysis.evaluator import evaluate, Evaluator

CORE_SHA = '6dfddceed84f5024d546f07c2f462557ecbb9360'
BINARY_SHA = '5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba'
BUDGET = {'provider_requests': 32, 'tool_calls': 128, 'total_tokens': 120000,
          'output_tokens': 32768, 'max_completion_tokens_per_request': 8192,
          'wall_seconds': 900, 'parallel_tool_calls': False, 'budget_resets': 0}


def imported(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def native_schema(description):
    properties, required = {}, []
    for arg in description['arguments']:
        shape = arg['shape']
        schema = {'type': 'array', 'items': {'type': 'string'}} if 'repeatable' in shape else {'type': 'string'}
        properties[arg['name']] = {**schema, 'description': shape}
        if arg['required']:
            required.append(arg['name'])
    return {'type': 'function', 'function': {'name': description['name'],
            'description': description['example'], 'parameters': {'type': 'object',
            'properties': properties, 'required': required, 'additionalProperties': False}}}


def public_assignment(task, late):
    return {'task_id': task['task_id'], 'active_writer': late['id'],
            'requirements': [{'writer': w['id'], 'public_obligations': w['obligations']} for w in task['writers']],
            'active_writer_assignment': late['obligations'],
            'instruction': 'Complete your original change on the current authoritative program. '
                           'Preserve the other writer requirements. Inspect current facts, edit, check and commit. '
                           'Compiler or commit success alone does not establish final joint correctness.'}


def model_input(common, tools):
    return {'model': 'gpt-5.6-luna', 'reasoning_effort': 'high', 'max_completion_tokens': 8192,
            'parallel_tool_calls': False, 'tools': tools,
            'messages': [{'role': 'system', 'content': 'You are maintaining an ALVA project using native semantic tools. '
                         'Continue the same writer assignment after the host has restored the current authority. '
                         'Use iterative inspect/edit/check/commit. Recovery history is historical, not current handles. '
                         'Re-inspect before edits. Only the supplied tools are available. Host final verification is independent. '
                         'If an optional historical snapshot tool is available, its use is entirely your choice.'},
                         {'role': 'user', 'content': encoded(common).decode('utf-8')}]}


def case(task, direction, binary, root, Loop, tool_schemas):
    cid = task['task_id'] + '-' + direction
    folder = root / 'cases' / cid
    project = folder / 'construction'
    project.mkdir(parents=True)
    for name, source in task['sources'].items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('x', encoding='utf-8', newline='\n') as f:
            f.write(source)
    seed = Agent(binary, cid + '-seed', folder / 'seed-events.jsonl')
    try:
        seed.ok('begin_transaction', project=str(project / 'alva.toml'))
        seed.ok('check_transaction')
        seed.ok('commit_transaction')
        save(folder / 'seed-transcript.json', seed.history)
    finally:
        seed.close()
    p0 = authority(project)
    initial = evaluate(binary, project, graph(binary, project), task['initial_evaluator'])
    save(folder / 'initial-qualification.json', initial)
    assert initial['joint_correctness'], initial
    shutil.copytree(project, folder / 'P0')
    winner, late = task['writers'] if direction == 'A_THEN_B' else list(reversed(task['writers']))
    agents = [Agent(binary, cid + '-' + w['id'], folder / (w['id'] + '-events.jsonl')) for w in (winner, late)]
    a, b = agents
    try:
        def prepare(agent, writer):
            agent.ok('begin_transaction', project=str(project / 'alva.toml'))
            agent.ok('register_recovery_intent', original_target=writer['target'], original_obligations=writer['obligations'])
            agent.ok('inspect_project')
            apply_plan(agent, writer['actions'])
            agent.ok('check_transaction')
        prepare(a, winner)
        if not task['control']:
            prepare(b, late)
        a.ok('commit_transaction')
        concurrent = authority(project)
        delta_graph = graph(binary, project)
        if task['control']:
            # True serial control: second writer only starts after first commit.
            prepare(b, late)
            rejection, snapshot = None, None
        else:
            rejection = b.call('commit_transaction')
            assert not rejection['ok'] and rejection['error_code'] == 'E_AEP_CONFLICT', rejection
            assert authority(project) == concurrent, 'stale write changed authority'
            snap_response = b.call('inspect_recovery_context')
            assert snap_response['ok'], snap_response
            context = snap_response['result']
            assert context['original_obligations'] == late['obligations']
            assert context['preserved_obligations'] == context['unresolved_obligations'] == late['obligations']
            assert context['validation_state'] == 'unknown'
            assert context['current_revision'] == concurrent['revision']
            assert context['original_base_revision'] == p0['revision']
            assert context['rejected_event_id'] == rejection['execution']['event_id']
            assert context['original_target']['entity'] == context['current_target']['entity']
            # Independently bind every delta target to actual authoritative graph nodes.
            p0_nodes = {n['revision']: n for n in graph(binary, folder / 'P0')['nodes']}
            current_nodes = {n['revision']: n for n in delta_graph['nodes']}
            for delta in context['concurrent_change_summary']['changed_targets']:
                if delta['before']:
                    assert delta['before']['revision'] in p0_nodes
                if delta['after']:
                    assert delta['after']['revision'] in current_nodes
            if winner['id'] == 'A' and task['expected_rename']:
                assert context['target_rebinding'] in ('renamed', 'renamed_and_signature_changed'), context
            snapshot = {'schema': 'alva.recovery-boundary-snapshot.v1', 'kind': 'historical_native_snapshot',
                        'boundary_id': cid, 'revision': concurrent['revision'], 'native_response': snap_response}
            save(folder / 'snapshot.json', snapshot)
        shutil.copytree(project, folder / 'boundary-project')
        save(folder / 'winner-transcript.json', a.history)
        save(folder / 'writer-transcript.json', b.history)
        history = [h for h in b.history if h['request']['tool'] not in ('register_recovery_intent', 'inspect_recovery_context')]
        assignment = public_assignment(task, late)
        if rejection:
            loop = Loop(assignment, history, lambda tool, args: b.call(tool, **args))
            assert loop.restart(rejection, str(project / 'alva.toml'))
            history = loop.conversation
            save(folder / 'default-restart-events.json', loop.events)
            unavailable = b.call('inspect_recovery_context')
            assert unavailable['error_code'] == 'E_AEP_RECOVERY_NOT_AVAILABLE'
            save(folder / 'native-after-restart.json', unavailable)
        else:
            history.append({'current_inspection': b.ok('inspect_project')})
        assert authority(project) == concurrent
        common = {'assignment': assignment, 'history': history, 'budget': BUDGET,
                  'current_authority': concurrent, 'stale_rejection': rejection,
                  'initial_proposal_origin': 'SCRIPTED_ZERO_MODEL_NATIVE_OPERATIONS',
                  'control': task['control'], 'project': str(project / 'alva.toml'),
                  'control_staging': 'second writer proposal is staged, not committed' if task['control'] else None}
        save(folder / 'common-input.json', common)
        # Histories contain only public task requirements and native public observations.
        for forbidden in ('final_evaluator', 'initial_evaluator', 'expected_rename', 'reference-answer', 'I1(', 'I2('):
            assert forbidden not in encoded(common).decode('utf-8')
        for arm in ('M', 'M+Csnap'):
            tools = copy.deepcopy(tool_schemas)
            if arm == 'M+Csnap':
                tools.append({'type': 'function', 'function': HOST_SNAPSHOT_TOOL})
            save(folder / ('input-' + arm.replace('+', '_') + '.json'), model_input(common, tools))
        # At the boundary, not both requirements may already have been completed.
        boundary_eval = evaluate(binary, project, delta_graph, task['final_evaluator'])
        assert not boundary_eval['joint_correctness']
        save(folder / 'boundary-evaluator.json', boundary_eval)
    finally:
        for agent in agents:
            agent.close()

    # Scripted legal witness from the frozen current authority, no evaluator feedback.
    reference = folder / 'reference-project'
    shutil.copytree(folder / 'boundary-project', reference)
    w = Agent(binary, cid + '-witness', folder / 'witness-events.jsonl')
    try:
        w.ok('begin_transaction', project=str(reference / 'alva.toml'))
        w.ok('inspect_project')
        start = len(w.history)
        apply_plan(w, late['actions'])
        w.ok('check_transaction')
        w.ok('commit_transaction')
        sequence = copy.deepcopy(w.history[start:])
        save(folder / 'witness-transcript.json', w.history)
    finally:
        w.close()
    verified = evaluate(binary, reference, graph(binary, reference), task['final_evaluator'])
    save(folder / 'reference-evaluator.json', verified)
    assert verified['joint_correctness'], verified
    # Both arms use the exact shipped 04A helper, including abort/begin, not begin_recovery.
    arm_results = {}
    for arm in ('M', 'M+Csnap'):
        scratch = folder / ('replay-' + arm.replace('+', '_'))
        shutil.copytree(folder / 'boundary-project', scratch)
        agent = Agent(binary, cid + '-replay-' + arm, folder / ('replay-' + arm + '-events.jsonl'))
        try:
            agent.ok('begin_transaction', project=str(scratch / 'alva.toml'))
            snap_path = folder / 'snapshot.json'
            reader = SnapshotReader(snap_path, digest(snap_path.read_bytes()), arm) if snapshot else None
            if reader:
                before = authority(scratch)
                observed = reader.inspect(before['revision'])
                assert observed['ok'] == (arm == 'M+Csnap')
                assert authority(scratch) == before
                save(folder / ('snapshot-read-test-' + arm.replace('+', '_') + '.json'), observed)
                if arm == 'M+Csnap':
                    assert reader.inspect('0' * 64)['error_code'] == 'HOST_SNAPSHOT_REVISION_MISMATCH'
            # No snapshot is required by the deterministic witness in either arm.
            if rejection:
                loop = Loop(assignment, history, lambda tool, args: agent.call(tool, **args))
                pending = iter(sequence)
                def turn(_assignment, _history):
                    record = next(pending, None)
                    if record is None:
                        return []
                    request = record['request']
                    return [(request['tool'], {k:v for k,v in request.items() if k not in ('tool','request_id')})]
                result = loop.run(rejection, str(scratch / 'alva.toml'), turn, lambda: True,
                                  lambda: 'PASSED' if evaluate(binary, scratch, graph(binary, scratch), task['final_evaluator'])['joint_correctness'] else 'FAILED')
                assert result == 'PASSED'
                save(folder / ('helper-' + arm.replace('+', '_') + '-events.json'), loop.events)
            else:
                # Control replay stages the same proposal and completes without restart.
                apply_plan(agent, late['actions'])
                agent.ok('check_transaction'); agent.ok('commit_transaction')
            result = evaluate(binary, scratch, graph(binary, scratch), task['final_evaluator'])
            assert result['joint_correctness']
            assert authority(scratch) == authority(reference)
            save(folder / ('replay-' + arm.replace('+', '_') + '-transcript.json'), agent.history)
            arm_results[arm] = {'witness_pass': True, 'final_authority': authority(scratch),
                                'snapshot_used_by_witness': False}
        finally:
            agent.close()
    # Targeted wrong variants are real native valid commits, not just edited result flags.
    negatives = []
    for i, spec in enumerate(task['final_evaluator']):
        scratch = folder / f'wrong-obligation-{i+1}'
        shutil.copytree(reference, scratch)
        agent = Agent(binary, cid + f'-negative-{i+1}')
        try:
            agent.ok('begin_transaction', project=str(scratch / 'alva.toml'))
            target = spec['functions'][0]['name']
            node = agent.ok('inspect_entity', entity=target)
            block = agent.ok('inspect_entity', entity=node['slots']['body'][0])
            literal = agent.ok('create_literal', type='i64', value='9999')['revision']
            agent.ok('replace_expression', parent=block['revision'], child=literal, position='step')
            agent.ok('check_transaction'); agent.ok('commit_transaction')
            result = evaluate(binary, scratch, graph(binary, scratch), task['final_evaluator'])
            assert not result['joint_correctness'] and not result['obligations'][i]['passed']
            save(folder / f'negative-{i+1}.json', {'transcript': agent.history, 'evaluator': result})
            negatives.append(True)
        finally:
            agent.close()
    scratch = folder / 'malformed'
    shutil.copytree(reference, scratch)
    agent = Agent(binary, cid + '-malformed')
    try:
        agent.ok('begin_transaction', project=str(scratch / 'alva.toml'))
        before = authority(scratch)
        fn = agent.ok('inspect_entity', entity=task['final_evaluator'][1]['functions'][0]['name'])
        block = agent.ok('inspect_entity', entity=fn['slots']['body'][0])
        bad = agent.ok('create_call', name='missing_validation_target', args=[])['revision']
        agent.ok('replace_expression', parent=block['revision'], child=bad, position='step')
        rejected_bad = agent.call('commit_transaction')
        assert not rejected_bad['ok'] and authority(scratch) == before
        save(folder / 'malformed-fail-closed.json', {'transcript': agent.history, 'authority_unchanged': True})
    finally:
        agent.close()
    return {'case_id': cid, 'task_id': task['task_id'], 'family': task['family'], 'control': task['control'],
            'status': 'PASS', 'P0': p0, 'boundary': concurrent, 'snapshot_sha256': digest(encoded(snapshot)) if snapshot else None,
            'rebinding': snapshot['native_response']['result']['target_rebinding'] if snapshot else 'NOT_APPLICABLE',
            'common_input_sha256': digest(encoded(common)), 'arm_witnesses': arm_results,
            'targeted_wrong_variants_detected': len(negatives), 'malformed_fail_closed': True,
            'model_calls_executed': 0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--core', type=Path, required=True)
    parser.add_argument('--private', type=Path, required=True)
    parser.add_argument('--universe', type=Path, required=True)
    args = parser.parse_args()
    core, root = args.core.resolve(), args.private.resolve()
    binary = core / 'alva/target/release/alva.exe'
    assert digest(binary.read_bytes()) == BINARY_SHA
    tasks = read(args.universe)
    assert len(tasks) == 48 and len({t['task_id'] for t in tasks}) == 48
    root.mkdir(parents=True, exist_ok=False)
    save(root / 'universe-before-qualification.json', {'input_sha256': digest(args.universe.read_bytes()),
         'tasks': [{'task_id': t['task_id'], 'family': t['family'], 'content_sha256': digest(encoded(t))} for t in tasks],
         'model_calls_executed': 0})
    helper_path = core / 'integrations/skills/alva/scripts/recovery_loop.py'
    Loop = imported('canonical_recovery_loop', helper_path).MinimalIterativeRecovery
    schema_agent = Agent(binary, '04b-schemas')
    try:
        descriptions = [schema_agent.ok('describe_operation', name=name) for name in NATIVE_TOOLS]
    finally:
        schema_agent.close()
    schemas = [native_schema(d) for d in descriptions]
    save(root / 'tool-descriptions.json', descriptions)
    save(root / 'tool-schemas.json', schemas)
    save(root / 'budget.json', BUDGET)
    schedule = []
    for t in tasks:
        for direction in ('A_THEN_B', 'B_THEN_A'):
            for arm in (('M', 'M+Csnap') if len(schedule) % 4 == 0 else ('M+Csnap', 'M')):
                schedule.append({'ordinal': len(schedule)+1, 'task_id': t['task_id'],
                                 'case_id': t['task_id'] + '-' + direction, 'direction': direction,
                                 'arm': arm, 'control': t['control']})
    save(root / 'schedule.json', schedule)
    results = []
    for task in tasks:
        for direction in ('A_THEN_B', 'B_THEN_A'):
            try:
                result = case(task, direction, binary, root, Loop, schemas)
            except Exception:
                result = {'case_id': task['task_id']+'-'+direction, 'task_id':task['task_id'],
                          'family':task['family'], 'control':task['control'], 'status':'FAIL',
                          'failure':traceback.format_exc(), 'model_calls_executed':0}
            save(root / 'case-results' / (result['case_id']+'.json'), result)
            results.append(result)
            print(result['case_id'], result['status'], flush=True)
    save(root / 'qualification.json', {'cases':results, 'model_calls_executed':0,
                                      'model_execution':'NOT_STARTED'})
    return 0 if all(r['status']=='PASS' for r in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
