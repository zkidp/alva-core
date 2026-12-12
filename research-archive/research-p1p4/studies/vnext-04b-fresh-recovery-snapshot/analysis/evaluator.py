"""Host-only independent structural and bounded arithmetic behavioral oracle.

Consumes authoritative AIR view and private requirements, never construction
plans or reference diffs. Unsupported syntax fails closed (no guessed semantics).
This is not a general ALVA interpreter or a complete proof of user intention.
"""
import operator
import subprocess


class Evaluator:
    def __init__(self, graph):
        self.nodes = {n['revision']: n for n in graph['nodes']}
        self.functions = {}
        for root in graph['roots']:
            module = self.nodes[root]
            for children in module['slots'].values():
                for child in children:
                    fn = self.nodes[child]
                    if fn['kind'] == 'function':
                        self.functions[module['fields']['name'] + '.' + fn['fields']['name']] = fn

    def run(self, name, args, depth=0):
        if depth > 100:
            raise ValueError('depth limit')
        fn = self.functions[name]
        params = fn['slots']['params']
        if len(params) != len(args):
            raise ValueError('arity mismatch')
        env = {self.nodes[p]['fields']['name']: v for p, v in zip(params, args)}
        return self.expr(fn['slots']['body'][0], env, name.rsplit('.', 1)[0], depth + 1)

    def expr(self, rev, env, module, depth):
        if depth > 200:
            raise ValueError('depth limit')
        node = self.nodes[rev]
        kind, f, slots = node['kind'], node['fields'], node['slots']
        child = lambda slot: self.expr(slots[slot][0], env, module, depth + 1)
        if kind == 'literal':
            value = f['value']
            if type(value) not in (int, bool):
                raise ValueError('unsupported literal')
            return value
        if kind in ('reference', 'ref'):
            return env[f['name']]
        if kind == 'block' and len(slots['steps']) == 1:
            return self.expr(slots['steps'][0], env, module, depth + 1)
        if kind == 'binary':
            operations = {'+': operator.add, '-': operator.sub, '*': operator.mul,
                          '>': operator.gt, '<': operator.lt, '==': operator.eq}
            value = operations[f['op']](child('left'), child('right'))
            if type(value) is int and not -(2**63) <= value < 2**63:
                raise ValueError('i64 overflow')
            return value
        if kind == 'call':
            name = f['name'] if '.' in f['name'] else module + '.' + f['name']
            return self.run(name, [self.expr(r, env, module, depth + 1) for r in slots['args']], depth + 1)
        if kind == 'if':
            return child('then') if child('cond') else child('else')
        raise ValueError('unsupported kind: ' + kind)

    def requirement(self, spec):
        details = []
        for name in spec.get('absent', []):
            details.append({'check': 'absent', 'target': name, 'ok': name not in self.functions})
        for rule in spec.get('functions', []):
            fn = self.functions.get(rule['name'])
            ok = fn is not None and len(fn['slots']['params']) == rule['arity']
            details.append({'check': 'signature', 'target': rule['name'], 'ok': ok})
        for test in spec['examples']:
            try:
                actual = self.run(test['function'], test['args'])
                ok, error = actual == test['expected'], None
            except (KeyError, ValueError, TypeError, IndexError) as exc:
                actual, ok, error = None, False, str(exc)
            details.append({'check': 'behavior', **test, 'actual': actual, 'ok': ok, 'error': error})
        return {'passed': all(item['ok'] for item in details), 'checks': details}


def evaluate(binary, project, graph, specification):
    command = [str(binary), 'project', 'check', str(project / 'alva.toml'), '--json']
    completed = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
    evidence = {'command': command, 'exit_code': completed.returncode,
                'stdout': completed.stdout, 'stderr': completed.stderr}
    evaluator = Evaluator(graph)
    obligations = [evaluator.requirement(s) for s in specification]
    values = [s['passed'] for s in obligations]
    return {'compiler': evidence, 'obligations': obligations,
            'joint_correctness': completed.returncode == 0 and all(values),
            'one_sided_intention_loss': values[0] != values[1],
            'storage_level_partial_write': 'NOT_INFERRED_FROM_INTENTIONS'}
