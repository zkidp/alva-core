"""Full 192-episode qualification using frozen response bytes; zero provider calls."""
import argparse
import copy
import hashlib
import json
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = REPO / 'studies/vnext-04b-fresh-recovery-snapshot'
sys.path.insert(0, str(SOURCE))
from harness import files, graph  # noqa: E402
from session import Episode  # noqa: E402
from analysis.evaluator import evaluate  # noqa: E402
from action_drain import execute_loop  # noqa: E402

ARCHIVE_SHA = 'd315ef171ec8eefae8c4a8861a1d092bab803f310622cec025bd37fc27715d71'
BINARY_SHA = '5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba'


def read(path):
    return json.loads(Path(path).read_text('utf-8'))


class ArchiveProvider:
    """Returns original bytes already in evidence; never accesses a network."""
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = 0

    def request(self, body, folder, ordinal, timeout):
        response, receipt = self.responses.pop(0)
        self.requests += 1
        assert receipt['ordinal'] == ordinal
        return copy.deepcopy(response), copy.deepcopy(receipt)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--private-freeze', required=True, type=Path)
    parser.add_argument('--core', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    archive, private, core = args.archive.resolve(), args.private_freeze.resolve(), args.core.resolve()
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    assert hashlib.sha256((core / 'alva/target/release/alva.exe').read_bytes()).hexdigest() == BINARY_SHA
    manifest = read(SOURCE / 'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    assert files(private) == manifest
    tasks = {t['task_id']: t for t in read(private / 'inputs/universe.json')}
    terminals, stages = Counter(), Counter()
    exact_prefixes = unaffected_exact = affected = drained = commit_joint = 0
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(prefix='alva-04e-') as temp:
        assert z.testzip() is None and len(z.namelist()) == 10853
        temp = Path(temp)
        for ordinal in range(1, 193):
            prefix = f'episodes/{ordinal:03d}'
            original = json.loads(z.read(prefix + '/result.json'))
            identity = original['identity']
            case = private / 'cases' / identity['case_id']
            case_prefix = f'cases/{identity["case_id"]}/'
            expected = {k[len(case_prefix):]: v for k, v in manifest.items() if k.startswith(case_prefix)}
            receipts = []
            for i, receipt in enumerate(original['attempts'], 1):
                raw = z.read(f'{prefix}/attempts/{i:03d}.response.raw')
                assert hashlib.sha256(raw).hexdigest() == receipt['response_sha256']
                receipts.append((json.loads(raw), receipt))
            provider = ArchiveProvider(receipts)
            episode = Episode(core, case, temp / f'{ordinal:03d}', identity['arm'], expected)
            try:
                first = z.read(prefix + '/attempts/001.request.json')
                result = execute_loop(episode, first, provider, None)
                assert provider.requests == len(original['attempts'])
                assert result['tools'][:len(original['tools'])] == original['tools']
                exact_prefixes += 1
                difference = len(result['tools']) - len(original['tools'])
                if difference == 0:
                    assert result['terminal'] == original['terminal']
                    unaffected_exact += 1
                else:
                    assert difference == 1 and original['terminal'] == 'BUDGET_EXHAUSTED'
                    affected += 1
                    extra = result['tools'][-1]
                    assert extra['result']['ok'] is True
                    drained += 1
                    name = extra['name']
                    stages['I' if name.startswith('inspect_') or name in ('resolve_entity', 'describe_operation')
                           else 'C' if name == 'check_transaction'
                           else 'K' if name == 'commit_transaction' else 'M'] += 1
                    if episode.committed:
                        task = tasks[identity['task_id']]
                        verdict = evaluate(episode.binary, episode.scratch,
                                           graph(episode.binary, episode.scratch), task['final_evaluator'])
                        assert verdict['joint_correctness']
                        commit_joint += 1
                terminals[result['terminal']] += 1
            finally:
                episode.close()
    assert exact_prefixes == 192 and unaffected_exact == 99
    assert affected == drained == 93 and stages == {'I': 44, 'M': 39, 'C': 6, 'K': 4}
    assert commit_joint == 4 and terminals == {'BUDGET_EXHAUSTED': 89, 'COMMITTED': 102,
                                                'MODEL_RESPONSE_INCOMPLETE': 1}
    value = {'status': 'PASS', 'episodes': 192, 'original_tool_prefix_exact': 192,
        'unaffected_outcomes_exact': 99, 'affected_episodes': 93,
        'returned_actions_drained': 93, 'drained_stage_counts': dict(sorted(stages.items())),
        'commit_joint_correct': 4, 'new_terminal_counts': dict(sorted(terminals.items())),
        'provider_transport_calls': 0, 'model_calls_executed': 0,
        'source_archive_sha256': ARCHIVE_SHA, 'binary_sha256': BINARY_SHA}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as stream:
        stream.write((json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode())
    print(json.dumps(value, sort_keys=True))


if __name__ == '__main__':
    main()
