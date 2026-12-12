"""Offline attribution; never constructs a provider or reads credentials.

All 108 operative groups are retained. OLD replay executes saved function calls
in a new scratch project, not new agent decisions. No frozen input is edited.
"""
import collections
import hashlib
import importlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[1]
PREV = REPO / 'studies/vnext-03-developmental-comparison'
POP = REPO / 'studies/alva-substrate-studies-v2/deterministic-universe/ss3-population-r1'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(obj, indent=2, sort_keys=True) + '\n').encode())


def calls(response):
    return [x for x in response.get('output', []) if x.get('type') == 'function_call']


def category(response):
    names = {x['name'] for x in calls(response)}
    if not names:
        return 'no_tool_response'
    labels = set()
    for name in names:
        if name in {'inspect_recovery_context', 'begin_recovery'}:
            labels.add('context_access_or_begin')
        elif name in {'apply_text_patch', 'stage_and_check'}:
            labels.add('patch')
        elif name in {'check_project', 'inspect_project', 'inspect', 'prepare_edit'}:
            labels.add('inspection_or_check')
        elif name in {'finish', 'commit'}:
            labels.add('completion')
        else:
            labels.add('other')
    return next(iter(labels)) if len(labels) == 1 else 'mixed'


def main():
    binary = Path(sys.argv[1]).resolve()
    assert sha(binary) == '059ae17f0edfd2cc323746509807f4358af52e66f850aab45393c1e236d0bec2'
    sys.path.insert(0, str(PREV))
    runner = importlib.import_module('run_vnext03')
    base = runner.load_base(REPO)
    # Defense in depth: replay must never enter a provider pathway.
    def forbidden(*args, **kwargs):
        raise AssertionError('MODEL_CALL_FORBIDDEN')
    base.Provider = forbidden
    base.run_conversation = forbidden
    sys.path.insert(0, str(POP))
    verifier = importlib.import_module('ss3_r1_final_verifier')
    result_path = PREV / 'results/VNEXT-03-DEVELOPMENTAL-RESULT.json'
    frozen = read(result_path)
    groups = collections.defaultdict(list)
    source_hashes = {}
    def bind(p):
        source_hashes[p.relative_to(REPO).as_posix()] = sha(p)
    for p in sorted((PREV / 'private-run/session-state').glob('*.json')):
        s = read(p)
        groups[(s['candidate_id'], s['interleaving'], s['arm'])].append(s)
        bind(p)
    raw = {}
    for p in sorted((PREV / 'private-run/raw-responses').glob('*/*.manifest.json')):
        m = read(p)
        response_path = p.with_name(p.name.replace('.manifest.json', '.json'))
        assert sha(response_path) == m['raw_response_sha256']
        raw[(m['session_id'], m['request_ordinal'])] = (m, read(response_path))
        bind(p)
        bind(response_path)
    assert len(raw) == 2388 and len(groups) == 108
    used = set()
    costs = collections.defaultdict(collections.Counter)
    rows = []
    scratch = HERE / 'private-replay'
    scratch.mkdir(exist_ok=True)
    for g in frozen['groups']:
        key = (g['candidate_id'], g['interleaving'], g['arm'])
        states = groups[key]
        by_role = {x['agent_role']: x for x in states}
        first = 'WRITER_2' if g['interleaving'] == 'W2_THEN_W1' else 'WRITER_1'
        stale = 'WRITER_1' if first == 'WRITER_2' else 'WRITER_2'
        actor = by_role[stale]
        initial = []
        for s in states:
            initial.extend((s['session_id'], m['request_ordinal']) for m in s['request_manifests'])
        n = g['provider_requests'] - len(initial)
        assert n > 0
        actor_keys = sorted((k for k in raw if k[0] == actor['session_id']), key=lambda k: k[1])
        recovery = actor_keys[-n:]
        assert not set(initial) & set(recovery)
        usage = collections.Counter()
        tool_counts = collections.Counter()
        for phase, keys in [('initial', initial), ('recovery', recovery)]:
            for k in keys:
                assert k not in used
                used.add(k)
                m, r = raw[k]
                usage.update(m['usage'])
                bucket = costs[(g['arm'], phase, category(r))]
                bucket['requests'] += 1
                bucket.update(m['usage'])
                if phase == 'recovery':
                    tool_counts.update(x['name'] for x in calls(r))
        assert dict(usage) == g['tokens'], (key, usage, g['tokens'])
        row = dict(zip(('candidate_id', 'interleaving', 'arm'), key))
        row.update(recovery_requests=n, recovery_tools=dict(tool_counts),
                   first_response_tools=[x['name'] for x in calls(raw[recovery[0]][1])],
                   operative_recovery_ordinals=[k[1] for k in recovery])
        if g['arm'] == 'OLD':
            seed = Path(by_role[first]['workspace'])
            assert base.tree_sha(seed) == by_role[first]['proposal_state_sha256']
            oracle_path = POP / 'frozen-population/qualification-evidence' / g['candidate_id'] / 'INDEPENDENT-INTENTION-ORACLE.json'
            bind(oracle_path)
            oracle = read(oracle_path)
            # TemporaryDirectory confines all writes/deletion to this new study.
            with tempfile.TemporaryDirectory(prefix='old-', dir=scratch) as temp:
                project = Path(temp) / 'project'
                shutil.copytree(seed, project)
                runtime = base.SessionRuntime(project, binary, 'A')
                before = verifier.verify(project, oracle, binary)
                accepted = rejected = changed = 0
                checkpoints = []
                action_trace = []
                for ordinal, k in enumerate(recovery, 1):
                    for call in calls(raw[k][1]):
                        try:
                            args = json.loads(call.get('arguments') or '{}')
                        except json.JSONDecodeError:
                            args = {}
                        event = runtime.execute(call.get('name', ''), args)
                        action_trace.append({'response': ordinal, 'tool': call['name'],
                                             'path': args.get('path'), 'applied': event.get('applied'),
                                             'state_changed': runtime.tool_events[-1]['before_sha256'] != runtime.tool_events[-1]['after_sha256']})
                        if call['name'] in {'apply_text_patch', 'stage_and_check'}:
                            accepted += event.get('applied') is True
                            rejected += event.get('applied') is False
                            e = runtime.tool_events[-1]
                            changed += e['before_sha256'] != e['after_sha256']
                    check = verifier.verify(project, oracle, binary)
                    checkpoints.append({'response': ordinal, 'predicates': check['predicates']})
                digest = base.tree_sha(project)
                assert digest == g['integrated_state_sha256'], key
                assert check == g['verification'], key
                row['replay'] = {'initial_predicates': before['predicates'], 'checkpoints': checkpoints,
                                 'action_trace': action_trace,
                                 'accepted_patches': accepted, 'rejected_patches': rejected,
                                 'state_changing_patches': changed,
                                 'final_hash_matches': True, 'final_verifier_matches': True}
        rows.append(row)
    assert len(used) == 2215
    unused = set(raw) - used
    assert len(unused) == 173
    all_usage = collections.Counter()
    superseded_usage = collections.Counter()
    for k, (m, r) in raw.items():
        all_usage.update(m['usage'])
        if k in unused:
            superseded_usage.update(m['usage'])
    for rel in ['studies/vnext-03-developmental-comparison/run_vnext03.py',
                'studies/vnext-03-developmental-comparison/build_freeze.py',
                'studies/alva-substrate-studies-v2/pilot-luna-v2/run_pilot.py',
                'studies/alva-substrate-studies-v2/formal-luna-v2/repair-01/repair_runtime.py',
                'studies/alva-substrate-studies-v2/formal-luna-v2/repair-01/run_repair_resume.py']:
        bind(REPO / rel)
    for p in POP.glob('ss3_r1*py'):
        bind(p)
    for p in (PREV / 'freeze').glob('*.json'):
        bind(p)
    for p in (PREV / 'visible-packages').glob('*.json'):
        bind(p)
    bind(REPO / 'studies/alva-substrate-studies-v2/formal-luna-v2/build_freeze.py')
    bind(REPO / 'studies/alva-substrate-studies-v2/pilot-luna-v2/build_freeze.py')
    bind(Path(__file__).resolve())
    bind(HERE / 'protocol.md')
    bind(result_path)
    summaries = {}
    for family in ('ALL', 'S06', 'S07'):
        rs = [r for r in rows if r['arm'] == 'OLD' and (family == 'ALL' or family in r['candidate_id'])]
        summaries[family] = {
            'groups': len(rs),
            'recovery_requests_distribution': dict(collections.Counter(r['recovery_requests'] for r in rs)),
            'accepted_patch_distribution': dict(collections.Counter(r['replay']['accepted_patches'] for r in rs)),
            'groups_with_rejected_patch': sum(r['replay']['rejected_patches'] > 0 for r in rs),
            'joint_pass_before_recovery': sum(all(r['replay']['initial_predicates'].values()) for r in rs),
            'joint_pass_after_first_response': sum(all(r['replay']['checkpoints'][0]['predicates'].values()) for r in rs),
            'compiler_pass_after_first_response': sum(r['replay']['checkpoints'][0]['predicates']['COMPILER'] for r in rs),
            'joint_pass_at_end': sum(all(r['replay']['checkpoints'][-1]['predicates'].values()) for r in rs),
            'first_joint_pass_response_distribution': dict(collections.Counter(next(c['response'] for c in r['replay']['checkpoints'] if all(c['predicates'].values())) for r in rs))}
    output = {'classification': 'OFFLINE_DESCRIPTIVE_AND_TRAJECTORY_TRUNCATION_NOT_CAUSAL',
              'start_head': '04f253a955188d38bac2e2a09bd85ce8505bbd73', 'model_calls': 0,
              'operative_requests': len(used), 'actual_requests': len(raw), 'superseded_requests': len(unused),
              'actual_usage': dict(all_usage), 'superseded_usage': dict(superseded_usage),
              'cost_buckets': [{'arm': a, 'phase': p, 'emitted_action_category': c, **dict(v)} for (a,p,c),v in sorted(costs.items())],
              'old_summary': summaries, 'groups': rows}
    write(HERE / 'derived/ATTRIBUTION.json', output)
    write(HERE / 'manifests/SOURCE-HASHES.json', {'files': source_hashes, 'old_binary_sha256': sha(binary)})
    write(HERE / 'derived/VALIDATION.json', {'status': 'PASS', 'model_calls': 0, 'all_raw_hashes_verified': len(raw),
          'operative_group_usage_exact': len(rows), 'old_final_hash_and_verifier_exact': 54,
          'attribution_sha256': sha(HERE / 'derived/ATTRIBUTION.json'),
          'sources_sha256': sha(HERE / 'manifests/SOURCE-HASHES.json')})
    print(json.dumps({'old_summary': summaries, 'cost_buckets': output['cost_buckets']}, indent=2))


if __name__ == '__main__':
    main()
