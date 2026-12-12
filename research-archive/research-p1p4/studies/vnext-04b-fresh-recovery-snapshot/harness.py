"""Zero-provider native boundary construction and revision-bound snapshot adapter.

Task material and evaluator specifications are private inputs, not bundled here.
No network/model client; no source reconstruction after initial authority.
"""
from __future__ import annotations
import copy
import hashlib
import json
import subprocess
from pathlib import Path


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode('utf-8')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


def files(root):
    return {p.relative_to(root).as_posix(): digest(p.read_bytes())
            for p in sorted(Path(root).rglob('*')) if p.is_file()}


class Agent:
    def __init__(self, binary, session, log=None):
        command = [str(binary), 'agent', '--session-id', session]
        if log:
            command += ['--event-log', str(log)]
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, text=True, encoding='utf-8')
        self.history = []

    def call(self, tool, **arguments):
        request = {'request_id': str(len(self.history) + 1), 'tool': tool, **arguments}
        self.process.stdin.write(json.dumps(request) + '\n')
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError(self.process.stderr.read())
        response = json.loads(line)
        self.history.append({'request': request, 'response': response})
        return response

    def ok(self, tool, **arguments):
        response = self.call(tool, **arguments)
        if not response['ok']:
            raise RuntimeError(json.dumps(response))
        return response['result']

    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=15)
        error = self.process.stderr.read()
        if self.process.returncode or error:
            raise RuntimeError(error)


def authority(project):
    pointer = (project / 'alva-air/current').read_text('utf-8').splitlines()
    return {'generation': pointer[0], 'revision': pointer[1],
            'air_sha256': digest((project / f'alva-air/gen-{pointer[0]}.air').read_bytes()),
            'current_sha256': digest((project / 'alva-air/current').read_bytes())}


def graph(binary, project):
    state = authority(project)
    command = [str(binary), 'air', 'view', str(project / f'alva-air/gen-{state["generation"]}.air')]
    completed = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', check=True)
    return json.loads(completed.stdout)


def descendants(agent, target):
    result, pending, seen = [], [target], set()
    while pending:
        node = agent.ok('inspect_entity', entity=pending.pop())
        if node['revision'] in seen:
            continue
        seen.add(node['revision'])
        result.append(node)
        pending.extend(c for children in node['slots'].values() for c in children)
    return result


def apply_plan(agent, actions):
    """Deterministic public-tool witness, NOT an agent hint or evaluator."""
    for action in actions:
        kind = action['kind']
        if kind == 'rename':
            agent.ok('rename_entity', entity=action['target'], new_name=action['new_name'])
        elif kind == 'literal':
            nodes = descendants(agent, action['target'])
            matches = [n for n in nodes if n['kind'] == 'literal' and n['fields'].get('value') == action['old']]
            if len(matches) != 1:
                raise ValueError(f'literal selector must uniquely match: {action}, {matches}')
            parents = [(n, slot) for n in nodes for slot, children in n['slots'].items()
                       if matches[0]['revision'] in children]
            if len(parents) != 1 or parents[0][1] not in ('left', 'right'):
                raise ValueError('literal witness needs one binary operand parent')
            literal = agent.ok('create_literal', type='i64', value=str(action['new']))['revision']
            agent.ok('replace_expression', parent=parents[0][0]['revision'], child=literal, position=parents[0][1])
        elif kind == 'signature':
            target = action['target']
            agent.ok('add_param', function=target, name='mode', type='i64')
            fn = agent.ok('inspect_entity', entity=target)
            block = agent.ok('inspect_entity', entity=fn['slots']['body'][0])
            if len(block['slots']['steps']) != 1:
                raise ValueError('signature witness expects a single-expression body')
            ref = agent.ok('create_reference', name='mode')['revision']
            body = agent.ok('create_binary', op='+', left=block['slots']['steps'][0], right=ref)['revision']
            agent.ok('replace_expression', parent=block['revision'], child=body, position='step')
            for caller in action['callers']:
                while True:
                    nodes = descendants(agent, caller)
                    calls = [n for n in nodes if n['kind'] == 'call' and
                             n['fields']['name'] in (target, target.rsplit('.', 1)[1]) and
                             len(n['slots']['args']) == 1]
                    if not calls:
                        break
                    arg = agent.ok('create_literal', type='i64', value='0')['revision']
                    agent.ok('add_call_arg', call=calls[0]['revision'], arg=arg)
        else:
            raise ValueError(f'unsupported construction action {kind}')


class SnapshotReader:
    """Host-only historical interface; never the native live inspector.

    SHA and schema are checked on EVERY read. The caller supplies the current
    authoritative revision, not an agent-supplied revision. No refresh API.
    """
    def __init__(self, path, expected_sha256, arm):
        self.path, self.expected, self.arm = Path(path), expected_sha256, arm

    def inspect(self, authoritative_revision):
        if self.arm != 'M+Csnap':
            return {'ok': False, 'error_code': 'HOST_SNAPSHOT_NOT_EXPOSED'}
        try:
            data = self.path.read_bytes()
        except OSError:
            return {'ok': False, 'error_code': 'HOST_SNAPSHOT_INTEGRITY'}
        if digest(data) != self.expected:
            return {'ok': False, 'error_code': 'HOST_SNAPSHOT_INTEGRITY'}
        try:
            item = json.loads(data)
            assert set(item) == {'schema', 'kind', 'boundary_id', 'revision', 'native_response'}
            assert item['schema'] == 'alva.recovery-boundary-snapshot.v1'
            assert item['kind'] == 'historical_native_snapshot'
            response = item['native_response']
            assert response['ok'] is True
            context = response['result']
            assert context['current_revision'] == item['revision']
            assert context['validation_state'] == 'unknown'
            assert context['original_obligations'] == context['preserved_obligations']
        except (AssertionError, KeyError, TypeError, ValueError):
            return {'ok': False, 'error_code': 'HOST_SNAPSHOT_MALFORMED'}
        if item['revision'] != authoritative_revision:
            return {'ok': False, 'error_code': 'HOST_SNAPSHOT_REVISION_MISMATCH'}
        return {'ok': True, 'kind': item['kind'], 'boundary_id': item['boundary_id'],
                'captured_authoritative_revision': item['revision'], 'historical_context': copy.deepcopy(context),
                'warning': 'Historical boundary snapshot, not live context or evidence of task verification.'}


NATIVE_TOOLS = [
    'inspect_project', 'inspect_module', 'inspect_function', 'inspect_entity', 'inspect_body',
    'resolve_entity', 'describe_operation', 'create_literal', 'create_reference', 'create_call',
    'create_binary', 'create_if', 'replace_expression', 'change_field', 'rename_entity',
    'add_param', 'add_call_arg', 'check_transaction', 'commit_transaction',
]
HOST_SNAPSHOT_TOOL = {
    'name': 'read_boundary_recovery_snapshot',
    'description': 'Optionally read a native historical RecoveryContext captured at this stale boundary. '
                   'Read-only, SHA-verified and bound to the current authoritative revision; not a live native inspector.',
    'parameters': {'type': 'object', 'properties': {}, 'additionalProperties': False},
}
