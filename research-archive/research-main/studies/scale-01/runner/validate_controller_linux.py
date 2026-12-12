"""Complete synthetic provider -> controller -> stdio -> Core -> OS evaluator.

Uses only this public toy fixture, never the sealed SCALE task archive.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from process_client import LocalService
from scheduler import Limits, run_wave


def validate(args):
    if sys.platform != 'linux':
        raise RuntimeError('UNSUPPORTED_PLATFORM')
    args.output.mkdir(parents=True, exist_ok=False)
    projects = args.output / 'fixtures'
    projects.mkdir()
    sha = hashlib.sha256(args.binary.read_bytes()).hexdigest()
    services = {}
    steps = {}
    expected_tools = {}
    count_tokens = None
    if args.tokenizer:
        from tokenizers import Tokenizer
        manifest = json.loads((Path(__file__).parents[1] / 'corpus' / 'SCALES-MANIFEST-V2.json').read_bytes())
        expected = manifest['provenance']['tokenizer_sha256']
        if hashlib.sha256(args.tokenizer.read_bytes()).hexdigest() != expected:
            raise ValueError('TOKENIZER_IDENTITY_MISMATCH')
        tokenizer = Tokenizer.from_file(str(args.tokenizer))
        def count_tokens(text):
            return len(tokenizer.encode(text, add_special_tokens=False).ids)

    def make(row):
        directory = projects / row['id']; directory.mkdir()
        (directory/'alva.toml').write_text('[project]\nname="controllercheck"\n[modules]\nm="m.alva"\nother="other.alva"\n')
        (directory/'m.alva').write_text('module m version "1";\nexport f;\nfn f(x: i64) -> i64 pure { x + 1 }\n')
        (directory/'other.alva').write_text('module other version "1";\nexport g;\nfn g(x: i64) -> i64 pure { x + 4 }\n')
        config = {'arm': row['arm'], 'binary': str(args.binary), 'binary_sha256': sha,
                  'project': str(directory/'alva.toml'), 'toolchain': str(args.toolchain),
                  'registry': str(args.registry), 'policy': {'component_modules': ['m']},
                  'assertions': '#[test] fn changed() { assert_eq!(crate::m::f(1), 3); }',
                  'evidence': str(args.output/'host-evidence'/row['id'])}
        path = projects/(row['id']+'.json'); path.write_text(json.dumps(config))
        service = LocalService(path, args.core)
        services[row['id']] = service
        expected_tools[row['id']] = service.tools
        return service

    def request(row):
        return {'messages': [{'role': 'user', 'content': 'Public synthetic plumbing check; not a model run.'}],
                'model': 'SYNTHETIC_NO_PROVIDER', 'case_id': row['id']}

    def provider(request):
        identity = request['case_id']
        ordinal = steps.get(identity, 0) + 1; steps[identity] = ordinal
        assert request['tools'] == expected_tools[identity]
        assert request['parallel_tool_calls'] is False
        previous = [m['content'] for m in request['messages'] if m['role'] == 'tool']
        receipts = [item for item in (json.loads(t) for t in previous if t.startswith('{'))
                    if item['status'] != 'WITHHELD']
        view = next((r['view_id'] for r in receipts if 'view_id' in r), None)
        if ordinal == 1:
            name, arguments = 'revision', {}
        elif ordinal == 2:
            name = 'prepare_change'
            arguments = {'view_id': view, 'edits': [{'kind': 'body', 'target': 'other.g', 'source': '{ x + 5 }'}]} if identity == 'N' else {
                'view_id': view, 'replacements': [{'path': 'other.alva', 'old': 'x + 4', 'new': 'x + 5'}]}
        elif ordinal == 3:
            assert receipts[-1]['status'] == 'REJECTED', receipts[-1]
            assert 'scope' in receipts[-1]['reason'].lower() or 'authorized' in receipts[-1]['reason'].lower()
            name = 'prepare_change'
            arguments = {'view_id': 'obsolete-view', 'edits': [{'kind': 'body', 'target': 'm.f', 'source': '{ x + 9 }'}]} if identity == 'N' else {
                'view_id': 'obsolete-view', 'replacements': [{'path': 'm.alva', 'old': 'x + 1', 'new': 'x + 9'}]}
        elif ordinal == 4:
            assert receipts[-1]['reason'].startswith('UNKNOWN_VIEW'), receipts[-1]
            name = 'read_target' if identity == 'N' else 'read'
            arguments = {'function': 'm.f'} if identity == 'N' else {'path': 'm.alva', 'start': 1, 'count': 3}
        elif ordinal == 5:
            assert 'x + 1' in previous[-1]
            name = 'prepare_change'
            arguments = {'view_id': view, 'edits': [{'kind': 'body', 'target': 'm.f', 'source': '{ x + 2 }'}]} if identity == 'N' else {
                'view_id': view, 'replacements': [{'path': 'm.alva', 'old': 'x + 1', 'new': 'x + 2'}]}
        elif ordinal == 6:
            assert receipts[-1]['status'] == 'PREPARED', receipts[-1]
            name, arguments = 'publish_change', {'proposal_id': receipts[-1]['proposal_id']}
        else:
            raise AssertionError('Unexpected extra provider callback')
        actions = [{'id': f'{identity}-{ordinal}', 'type': 'function',
                    'function': {'name': name, 'arguments': json.dumps(arguments)}}]
        if ordinal == 1:
            actions.insert(0, {'id': f'{identity}-ordinary-invalid', 'type': 'function',
                              'function': {'name': 'prepare_change', 'arguments': '{}'}})
        if ordinal == 3:
            actions.append({'id': f'{identity}-stale-tail', 'type': 'function',
                            'function': {'name': 'finish', 'arguments': '{}'}})
        return {'status': 'completed', 'id': f'synthetic-{identity}-{ordinal}',
                'model': 'SYNTHETIC_NO_PROVIDER',
                'message': {'role': 'assistant', 'content': None, 'tool_calls': actions},
                'usage': {'input_tokens': 18, 'output_tokens': 2, 'total_tokens': 20}}

    rows = run_wave([{'id': arm, 'arm': arm} for arm in ('T0', 'T1', 'N')],
                    args.output/'synthetic-wave', make, provider, request,
                    Limits(8, 12, 1000, 180, 256, 131072), count_tokens=count_tokens)
    for row in rows:
        assert row['stop_reason'] == 'SERVICE_TERMINAL', row
        host = json.loads((args.output/'host-evidence'/row['id']/'host-summary.json').read_bytes())
        assert host['source_unchanged']
        assert (args.output/'host-evidence'/row['id']/'authority/current').exists()
        journal = [json.loads(line) for line in (args.output/'synthetic-wave'/row['id']/'events.jsonl').read_text().splitlines()]
        assert any(item['event'] == 'conflict_tail_stopped' for item in journal)
        assert not any(item['event'] == 'tool_dispatch_started' and item['call_id'].endswith('-stale-tail')
                       for item in journal)
    assert len(rows) == 3
    summary = {'classification': 'SYNTHETIC_PROVIDER_ENGINEERING_ONLY', 'model_generation_calls': 0,
               'input_count_calls': 0, 'compiler_sha256': sha, 'synthetic_callback_count': sum(steps.values()),
               'rows': rows, 'all_passed': True}
    (args.output/'VALIDATION.json').write_text(json.dumps(summary, indent=2)+'\n')
    print('Full controller/stdio/Host/isolated behavior: three arms PASS; real provider calls 0')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('core', 'binary', 'toolchain', 'registry', 'output'):
        parser.add_argument('--'+name, type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument('--tokenizer', type=lambda p: Path(p).resolve())
    validate(parser.parse_args())
