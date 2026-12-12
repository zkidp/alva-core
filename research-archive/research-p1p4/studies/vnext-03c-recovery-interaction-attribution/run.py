"""VNext-03C: paired recovery-only SINGLE versus ITERATIVE.

No core changes. Frozen initial writer proposals/history are reused. Private
requests, all attempts, raw responses and tool outputs are retained locally.
"""
from __future__ import annotations
import argparse
import collections
import concurrent.futures
import copy
import hashlib
import importlib
import json
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PREV = REPO / 'studies/vnext-03-developmental-comparison'
POP = REPO / 'studies/alva-substrate-studies-v2/deterministic-universe/ss3-population-r1'
START = '708f2c6bbb946da25a42b64d2177d34bdda128d9'
CORE = 'd95b0b97b8817517a8eb60cdab945aa0ff070f4e'
BINARY_SHA = '059ae17f0edfd2cc323746509807f4358af52e66f850aab45393c1e236d0bec2'
MODEL = 'gpt-5.6-luna'
PROMPT = ('Your proposed commit was rejected because the other writer committed first. '
          'The current project contains that concurrent change. Continue only your original '
          'public writer assignment against the current state. Re-inspect the current public project before continuing.')
PRIVATE = HERE / 'private-run'


def canonical(x):
    return (json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n').encode()


def digest(x):
    return hashlib.sha256(x).hexdigest()


def sha(p):
    return digest(p.read_bytes())


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def write(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(canonical(x))


def exclusive(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(data)


def modules():
    sys.path.insert(0, str(PREV))
    runner = importlib.import_module('run_vnext03')
    base = runner.load_base(REPO)
    sys.path.insert(0, str(POP))
    verifier = importlib.import_module('ss3_r1_final_verifier')
    return base, verifier


def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args], text=True).strip()


def body(package, history, usage):
    cap = min(32768, package['remaining_output'] - usage.get('output_tokens', 0),
              package['remaining_total'] - usage.get('total_tokens', 0))
    return {'model': MODEL, 'instructions': package['instructions'], 'input': history,
            'tools': package['tools'], 'reasoning': {'effort': 'high'},
            'max_output_tokens': cap, 'parallel_tool_calls': False, 'store': False,
            'background': False, 'stream': False, 'truncation': 'disabled',
            'prompt_cache_key': package['pair_id']}


def loop(package, runtime, request, single, clock=time.monotonic):
    history = copy.deepcopy(package['history'])
    history.append({'role': 'user', 'content': [{'type': 'input_text', 'text': PROMPT}]})
    usage = collections.Counter()
    records = []
    started = clock()
    first_mutating = first_patch_attempt = None
    accepted = rejected = 0
    terminal = None
    while terminal is None:
        if clock() - started >= 1200:
            terminal = 'WALLCLOCK_EXHAUSTED'
            break
        payload = body(package, history, usage)
        if payload['max_output_tokens'] < 16:
            terminal = 'BUDGET_EXHAUSTED'
            break
        ordinal = len(records) + 1
        response, met = request(ordinal, payload)
        usage.update(met['usage'])
        history.extend(response.get('output', []))
        events = []
        calls = [x for x in response.get('output', []) if x.get('type') == 'function_call']
        for call in calls:
            try:
                arguments = json.loads(call.get('arguments') or '{}')
            except json.JSONDecodeError:
                arguments = {}
            result = runtime.execute(call.get('name', ''), arguments)
            event = runtime.tool_events[-1]
            events.append(event)
            if call.get('name') == 'apply_text_patch':
                first_patch_attempt = first_patch_attempt or ordinal
                accepted += result.get('applied') is True
                rejected += result.get('applied') is False
            if event['before_sha256'] != event['after_sha256']:
                first_mutating = first_mutating or ordinal
            history.append({'type': 'function_call_output', 'call_id': call.get('call_id'),
                            'output': json.dumps(result, ensure_ascii=False, sort_keys=True)})
        records.append({'response_ordinal': ordinal, 'request_sha256': met['request_body_sha256'],
                        'usage': met['usage'], 'tools': [x.get('name') for x in calls], 'events': events})
        if single:
            terminal = 'SINGLE_RESPONSE_LIMIT'
        elif runtime.finished:
            terminal = 'FINISHED'
        elif not calls:
            terminal = 'MODEL_DECLARED_COMPLETE'
    return {'terminal': terminal, 'usage': dict(usage), 'responses': records,
            'history': history, 'wall_seconds': clock() - started,
            'first_mutating_response_ordinal': first_mutating,
            'first_patch_attempt_response_ordinal': first_patch_attempt,
            'successful_patches': accepted, 'rejected_patches': rejected,
            'tool_calls': sum(len(x['tools']) for x in records), 'provider_requests': len(records),
            'budget_exhaustion': terminal in {'BUDGET_EXHAUSTED', 'WALLCLOCK_EXHAUSTED'}}


class Provider:
    """One attempt per request. Ambiguous failures STOP, never regenerate."""
    def __init__(self, key, base):
        self.key, self.base = key, base
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.estimated_cost = 0.0

    def request(self, episode, ordinal, payload):
        if self.stop.is_set():
            raise RuntimeError('HOLD_PROVIDER_STOPPED')
        root = PRIVATE / 'episodes' / episode / 'requests'
        data = canonical(payload)
        with self.lock:
            if self.estimated_cost + 4 * 120000 * 1.20 / 1e6 > 50:
                self.stop.set()
                raise RuntimeError('HOLD_COST_CEILING')
        # Pending marker prevents silent repetition after a crash or timeout.
        exclusive(root / f'{ordinal:03d}.request.json', data)
        meta = {'request_body_sha256': digest(data), 'attempt': 1, 'ordinal': ordinal,
                'started_unix': time.time(), 'status': 'PENDING'}
        exclusive(root / f'{ordinal:03d}.attempt.json', canonical(meta))
        req = urllib.request.Request('https://api.openai.com/v1/responses', data=data,
              headers={'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json'}, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=180) as reply:
                raw, status = reply.read(), reply.status
        except urllib.error.HTTPError as exc:
            raw, status = exc.read(), exc.code
        except Exception as exc:
            self.stop.set()
            write(root / f'{ordinal:03d}.failure.json', {'type': type(exc).__name__, 'status': 'UNKNOWN_PROVIDER_OUTCOME'})
            raise RuntimeError('HOLD_AMBIGUOUS_PROVIDER_OUTCOME') from None
        exclusive(root / f'{ordinal:03d}.response.json', raw)
        response = json.loads(raw)
        meta.update(status=status, raw_response_sha256=digest(raw), finished_unix=time.time(),
                    response_model=response.get('model'), usage=self.base.usage_of(response))
        exclusive(root / f'{ordinal:03d}.manifest.json', canonical(meta))
        if status != 200 or response.get('model') != MODEL or response.get('status') not in {'completed', 'incomplete'}:
            self.stop.set()
            raise RuntimeError('HOLD_PROVIDER_RESPONSE_CONTRACT')
        with self.lock:
            self.estimated_cost += self.base.cost_of(meta['usage'])
        return response, meta


def build(binary):
    base, _ = modules()
    if (HERE / 'freeze/FREEZE.json').exists():
        raise RuntimeError('FREEZE_ALREADY_EXISTS')
    if sha(binary) != BINARY_SHA:
        raise RuntimeError('WRONG_BINARY')
    states = collections.defaultdict(dict)
    for p in sorted((PREV / 'private-run/session-state').glob('*.json')):
        s = read(p)
        if s['arm'] == 'OLD':
            states[(s['candidate_id'], s['interleaving'])][s['agent_role']] = (s, p)
    if len(states) != 54:
        raise RuntimeError('WRONG_POPULATION')
    cases, sources = [], {}
    def bind(p):
        sources[p.relative_to(REPO).as_posix()] = sha(p)
    for index, ((candidate, interleaving), writers) in enumerate(sorted(states.items())):
        first = 'WRITER_2' if interleaving == 'W2_THEN_W1' else 'WRITER_1'
        stale = 'WRITER_1' if first == 'WRITER_2' else 'WRITER_2'
        actor, actor_path = writers[stale]
        current, current_path = writers[first]
        for s, p in writers.values():
            bind(p)
            if base.tree_sha(Path(s['workspace'])) != s['proposal_state_sha256']:
                raise RuntimeError('PROPOSAL_CHANGED')
            for f in Path(s['workspace']).rglob('*'):
                if f.is_file():
                    bind(f)
        pkg_path = PREV / 'visible-packages' / (actor['session_id'] + '.json')
        original = read(pkg_path)
        bind(pkg_path)
        if [x['name'] for x in original['tools']] != ['inspect_project', 'apply_text_patch', 'check_project', 'commit', 'finish']:
            raise RuntimeError('WRONG_TOOLS')
        pair = 'LUNA-VNEXT03C-' + digest(f'{candidate}|{interleaving}'.encode())[:24].upper()
        package = {'pair_id': pair, 'history': actor['history'], 'instructions': base.COMMON_INSTRUCTIONS,
                   'tools': original['tools'], 'assignment': original['writer_assignment'],
                   'remaining_total': 120000 - actor['usage']['total_tokens'],
                   'remaining_output': 32768 - actor['usage']['output_tokens']}
        if min(package['remaining_total'], package['remaining_output']) < 16:
            raise RuntimeError('NO_RECOVERY_BUDGET')
        private_path = PRIVATE / 'packages' / (pair + '.json')
        exclusive(private_path, canonical(package))
        bind(private_path)
        oracle = POP / 'frozen-population/qualification-evidence' / candidate / 'INDEPENDENT-INTENTION-ORACLE.json'
        bind(oracle)
        cases.append({'case_ordinal': index + 1, 'pair_id': pair, 'candidate_id': candidate,
                      'interleaving': interleaving, 'stale_actor': stale,
                      'source_state': current_path.relative_to(REPO).as_posix(),
                      'initial_project_sha256': current['proposal_state_sha256'],
                      'history_sha256': digest(canonical(actor['history'])),
                      'assignment_sha256': digest(original['writer_assignment'].encode()),
                      'package_sha256': sha(private_path),
                      'remaining_total': package['remaining_total'], 'remaining_output': package['remaining_output'],
                      'arm_order': ['SINGLE', 'ITERATIVE'] if index % 2 == 0 else ['ITERATIVE', 'SINGLE']})
    for rel in ['run.py', 'test_run.py', 'protocol.md']:
        bind(HERE / rel)
    for rel in ['run_vnext03.py', 'build_freeze.py', 'results/VNEXT-03-DEVELOPMENTAL-RESULT.json']:
        bind(PREV / rel)
    for p in (REPO / 'studies/alva-substrate-studies-v2/pilot-luna-v2').glob('*.py'):
        bind(p)
    for p in POP.glob('ss3_r1*py'):
        bind(p)
    freeze = {'classification': 'DEVELOPMENTAL_MECHANISM_ATTRIBUTION_NOT_CONFIRMATORY',
              'start_head': START, 'core_commit': CORE, 'binary_sha256': BINARY_SHA,
              'model': MODEL, 'reasoning': 'high', 'cases': cases, 'episodes': 108,
              'recovery_prompt': PROMPT, 'case_concurrency': 4, 'sources': sources,
              'model_calls_before_freeze': 0, 'batch_patch': 'DEFERRED',
              'confirmatory_effectiveness_study': 'NOT_AUTHORIZED'}
    write(HERE / 'freeze/FREEZE.json', freeze)
    print(json.dumps({'status': 'FROZEN_ZERO_CALL', 'cases': 54, 'episodes': 108, 'sha256': sha(HERE / 'freeze/FREEZE.json')}))


def validate(binary):
    freeze = read(HERE / 'freeze/FREEZE.json')
    if sha(binary) != freeze['binary_sha256']:
        raise RuntimeError('BINARY_CHANGED')
    observed = subprocess.check_output(['git', '-C', str(binary.parents[2]), 'rev-parse', 'HEAD'], text=True).strip()
    if observed != CORE:
        raise RuntimeError('CORE_CHANGED')
    for rel, expected in freeze['sources'].items():
        if sha(REPO / rel) != expected:
            raise RuntimeError('SOURCE_CHANGED: ' + rel)
    return freeze


def episode(case, arm, package, provider, binary, base, verifier):
    eid = case['pair_id'] + '-' + arm
    root = PRIVATE / 'episodes' / eid
    sealed = root / 'SEALED.json'
    if sealed.exists():
        return read(sealed)['summary']
    if root.exists():
        raise RuntimeError('HOLD_UNSEALED_EPISODE_NO_AUTOMATIC_RETRY: ' + eid)
    current = read(REPO / case['source_state'])
    # SAME absolute project path for both arms of a pair. No arm label can leak
    # through compiler paths. The previous episode's final project is archived.
    workspace = PRIVATE / 'workspaces' / case['pair_id']
    if workspace.exists():
        resolved = workspace.resolve()
        if resolved.parent != (PRIVATE / 'workspaces').resolve():
            raise RuntimeError('UNSAFE_SCRATCH_PATH')
        shutil.rmtree(resolved)
    shutil.copytree(Path(current['workspace']), workspace)
    if base.tree_sha(workspace) != case['initial_project_sha256']:
        raise RuntimeError('BOUNDARY_STATE_MISMATCH')
    root.mkdir(parents=True)
    write(root / 'START.json', {'case': case, 'arm': arm, 'package_sha256': digest(canonical(package))})
    runtime = base.SessionRuntime(workspace, binary, 'A')
    outcome = loop(package, runtime, lambda n, p: provider.request(eid, n, p), arm == 'SINGLE')
    oracle = read(POP / 'frozen-population/qualification-evidence' / case['candidate_id'] / 'INDEPENDENT-INTENTION-ORACLE.json')
    verification = verifier.verify(workspace, oracle, binary)
    shutil.copytree(workspace, root / 'final-project')
    summary = {k: v for k, v in outcome.items() if k not in {'history', 'responses'}}
    summary.update(pair_id=case['pair_id'], candidate_id=case['candidate_id'], interleaving=case['interleaving'], arm=arm,
                   first_request_sha256=outcome['responses'][0]['request_sha256'] if outcome['responses'] else None,
                   final_project_sha256=base.tree_sha(workspace), verification=verification,
                   joint_correctness=verification['status'] == 'PASS',
                   one_sided_intention_satisfaction=bool(verification['predicates']['I1']) ^ bool(verification['predicates']['I2']),
                   storage_partial_write='NOT_MEASURED')
    write(root / 'SEALED.json', {'summary': summary, 'outcome': outcome})
    print(json.dumps({'episode': eid, 'terminal': summary['terminal'], 'requests': summary['provider_requests'],
                      'joint_correctness': summary['joint_correctness']}), flush=True)
    return summary


def aggregate(freeze, base):
    rows = [read(p)['summary'] for p in sorted((PRIVATE / 'episodes').glob('*/SEALED.json'))]
    if len(rows) != 108:
        raise RuntimeError('INCOMPLETE_EPISODES')
    manifests = sorted((PRIVATE / 'episodes').glob('*/requests/*.manifest.json'))
    actual_usage = collections.Counter()
    sources = {}
    for p in sorted((PRIVATE / 'episodes').rglob('*')):
        if p.is_file():
            sources[p.relative_to(HERE).as_posix()] = sha(p)
    for p in manifests:
        m = read(p)
        prefix = p.name.replace('.manifest.json', '')
        if sha(p.with_name(prefix + '.response.json')) != m['raw_response_sha256']:
            raise RuntimeError('RESPONSE_HASH_CHANGED')
        if sha(p.with_name(prefix + '.request.json')) != m['request_body_sha256']:
            raise RuntimeError('REQUEST_HASH_CHANGED')
        actual_usage.update(m['usage'])
    by_arm = {}
    for arm in ['SINGLE', 'ITERATIVE']:
        rs = [r for r in rows if r['arm'] == arm]
        usage = collections.Counter()
        for r in rs:
            usage.update(r['usage'])
        by_arm[arm] = {'episodes': len(rs), 'joint_correct': sum(r['joint_correctness'] for r in rs),
                       'provider_requests': sum(r['provider_requests'] for r in rs), 'usage': dict(usage),
                       'successful_patches': sum(r['successful_patches'] for r in rs),
                       'tool_calls': sum(r['tool_calls'] for r in rs),
                       'wall_seconds_sum': sum(r['wall_seconds'] for r in rs),
                       'budget_exhaustion': sum(r['budget_exhaustion'] for r in rs),
                       'first_mutating_response_distribution': dict(collections.Counter(str(r['first_mutating_response_ordinal']) for r in rs))}
    paired = []
    for candidate in sorted({r['candidate_id'] for r in rows}):
        rs = [r for r in rows if r['candidate_id'] == candidate]
        scores = {a: sum(r['joint_correctness'] for r in rs if r['arm'] == a) / 3 for a in by_arm}
        paired.append({'candidate_id': candidate, **scores, 'difference': scores['ITERATIVE'] - scores['SINGLE']})
    checks = {'episodes_108': len(rows) == 108,
              'pair_first_requests_identical': all(len({r['first_request_sha256'] for r in rows if r['pair_id'] == c['pair_id']}) == 1 for c in freeze['cases']),
              'single_one_response': all(r['provider_requests'] == 1 for r in rows if r['arm'] == 'SINGLE'),
              'request_accounting': len(manifests) == sum(r['provider_requests'] for r in rows),
              'no_unresolved_attempts': len(list((PRIVATE / 'episodes').glob('*/requests/*.attempt.json'))) == len(manifests)}
    expected_usage = collections.Counter()
    for r in rows:
        expected_usage.update(r['usage'])
    checks['usage_reconciles'] = dict(expected_usage) == dict(actual_usage)
    result = {'classification': freeze['classification'], 'freeze_sha256': sha(HERE / 'freeze/FREEZE.json'),
              'by_arm': by_arm, 'episodes': rows, 'task_paired_scores': paired,
              'mean_task_paired_difference': sum(r['difference'] for r in paired) / 18,
              'actual_provider_requests': len(manifests), 'actual_usage': dict(actual_usage),
              'estimated_cost_usd_inherited_rate_card_not_invoice': sum(base.cost_of(read(p)['usage']) for p in manifests),
              'confirmatory_effectiveness_study': 'NOT_AUTHORIZED', 'fresh_independent_validation': 'NOT_STARTED'}
    write(HERE / 'results/RESULT.json', result)
    write(HERE / 'results/EVIDENCE-HASHES.json', sources)
    write(HERE / 'results/VALIDATION.json', {'status': 'PASS' if all(checks.values()) else 'HOLD', 'checks': checks,
           'result_sha256': sha(HERE / 'results/RESULT.json'), 'evidence_sha256': sha(HERE / 'results/EVIDENCE-HASHES.json')})
    print(json.dumps({'by_arm': by_arm, 'checks': checks, 'task_difference': result['mean_task_paired_difference']}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['freeze', 'validate', 'run', 'aggregate'])
    ap.add_argument('--binary', type=Path, required=True)
    ap.add_argument('--key-file', type=Path)
    args = ap.parse_args()
    binary = args.binary.resolve()
    if args.mode == 'freeze':
        return build(binary)
    freeze = validate(binary)
    if args.mode == 'validate':
        print(json.dumps({'status': 'PASS', 'cases': len(freeze['cases']), 'model_calls': 0}))
        return
    base, verifier = modules()
    if args.mode == 'run':
        branch = git('branch', '--show-current')
        if git('status', '--porcelain') or git('rev-parse', 'HEAD') != git('rev-parse', 'origin/' + branch):
            raise RuntimeError('HOLD_FREEZE_NOT_PUSHED_CLEAN')
        key = base.load_key(args.key_file)
        provider = Provider(key, base)
        for p in (PRIVATE / 'episodes').glob('*/requests/*.manifest.json'):
            provider.estimated_cost += base.cost_of(read(p)['usage'])
        def run_case(case):
            package = read(PRIVATE / 'packages' / (case['pair_id'] + '.json'))
            for arm in case['arm_order']:
                episode(case, arm, package, provider, binary, base, verifier)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            jobs = [pool.submit(run_case, c) for c in freeze['cases']]
            for job in concurrent.futures.as_completed(jobs):
                try:
                    job.result()
                except Exception:
                    provider.stop.set()
                    for pending in jobs:
                        pending.cancel()
                    raise
    aggregate(freeze, base)


if __name__ == '__main__':
    main()
