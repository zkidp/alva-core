"""Local episode host. No provider transport; this module cannot call a model.

The first request is the frozen input JSON, not a newly constructed prompt.
Scratch projects are private execution state; frozen boundary files stay read-only.
The provider-owning caller must meter every attempt using record_provider_usage.
"""
import copy
import shutil
import time
from pathlib import Path
from harness import Agent, NATIVE_TOOLS, SnapshotReader, authority, digest, read
from qualify import BINARY_SHA, BUDGET, imported


class Episode:
    def __init__(self, core, case_dir, scratch, arm, expected_case_files):
        if arm not in ('M', 'M+Csnap'):
            raise ValueError('unknown arm')
        self.core, self.case, self.arm = Path(core), Path(case_dir), arm
        self.scratch = Path(scratch)
        # Bind to the externally frozen manifest, never trust a hash computed
        # from the file being read as the expected value.
        needed = {'common-input.json', 'writer-transcript.json', 'input-' + arm.replace('+', '_') + '.json'}
        needed.update(p.relative_to(self.case).as_posix() for p in (self.case / 'boundary-project').rglob('*') if p.is_file())
        if (self.case / 'snapshot.json').exists():
            needed.add('snapshot.json')
        for relative in needed:
            if relative not in expected_case_files or digest((self.case / relative).read_bytes()) != expected_case_files[relative]:
                raise ValueError('frozen input integrity mismatch: ' + relative)
        self.binary = self.core / 'alva/target/release/alva.exe'
        if digest(self.binary.read_bytes()) != BINARY_SHA:
            raise ValueError('binary mismatch')
        self.first_request = read(self.case / ('input-' + arm.replace('+', '_') + '.json'))
        self.common = read(self.case / 'common-input.json')
        shutil.copytree(self.case / 'boundary-project', self.scratch)
        self.agent = Agent(self.binary, self.case.name + '-' + arm + '-episode')
        self.agent.ok('begin_transaction', project=str(self.scratch / 'alva.toml'))
        if self.common['control']:
            # Replay only actual public proposal operations on serial current authority.
            # Begin/register/project inspection are host setup, never model tool grants.
            for row in read(self.case / 'writer-transcript.json'):
                request = row['request']
                if request['tool'] in NATIVE_TOOLS:
                    self.agent.ok(request['tool'], **{k:v for k,v in request.items() if k not in ('tool','request_id')})
        self.events = []
        self.usage = {'provider_requests': 0, 'tool_calls': 0, 'total_tokens': 0, 'output_tokens': 0}
        self.started = time.monotonic()
        self.committed, self.closed = False, False
        self.verification = 'UNKNOWN'
        path = self.case / 'snapshot.json'
        self.reader = SnapshotReader(path, expected_case_files['snapshot.json'], arm) if path.exists() else None
        Loop = imported('episode_default_recovery', self.core / 'integrations/skills/alva/scripts/recovery_loop.py').MinimalIterativeRecovery
        self.loop = Loop(self.common['assignment'], self.common['history'], self._native)

    def budget_available(self, for_new_request=False):
        return (not self.committed and time.monotonic() - self.started < BUDGET['wall_seconds'] and
                (self.usage['provider_requests'] < BUDGET['provider_requests'] if for_new_request else
                 self.usage['provider_requests'] <= BUDGET['provider_requests']) and
                all(self.usage[key] < BUDGET[key] for key in ('tool_calls','total_tokens','output_tokens')))

    def record_provider_usage(self, total_tokens, output_tokens):
        # Every actual attempt, including failed attempts, increments requests.
        if min(total_tokens, output_tokens) < 0 or output_tokens > total_tokens:
            raise ValueError('invalid usage')
        self.usage['provider_requests'] += 1
        self.usage['total_tokens'] += total_tokens
        self.usage['output_tokens'] += output_tokens

    def _native(self, tool, arguments):
        self.usage['tool_calls'] += 1
        return self.agent.call(tool, **arguments)

    def dispatch(self, name, arguments):
        if not self.budget_available():
            return {'ok': False, 'error_code': 'HOST_BUDGET_OR_EPISODE_STOP'}
        if name == 'read_boundary_recovery_snapshot':
            self.usage['tool_calls'] += 1
            if arguments:
                result = {'ok': False, 'error_code': 'HOST_INVALID_ARGUMENTS'}
            elif self.arm != 'M+Csnap':
                result = {'ok': False, 'error_code': 'HOST_SNAPSHOT_NOT_EXPOSED'}
            elif self.reader is None:
                result = {'ok': False, 'error_code': 'HOST_NO_STALE_BOUNDARY_SNAPSHOT'}
            else:
                result = self.reader.inspect(authority(self.scratch)['revision'])
        elif name not in NATIVE_TOOLS:
            result = {'ok': False, 'error_code': 'HOST_TOOL_NOT_EXPOSED'}
        else:
            result = self.loop.call(name, arguments)
            if self.loop.conflict(result):
                # Preserve original assignment/history, never use begin_recovery.
                if BUDGET['tool_calls'] - self.usage['tool_calls'] < 3:
                    result = {'ok': False, 'error_code': 'HOST_BUDGET_EXHAUSTED_BEFORE_RESTART', 'native_rejection': result}
                else:
                    self.loop.restart(result, str(self.scratch / 'alva.toml'))
            if name == 'commit_transaction' and result['ok']:
                self.committed = True
                # No verification inference and no hidden evaluator feedback here.
        self.events.append({'tool': name, 'arguments': copy.deepcopy(arguments), 'response': copy.deepcopy(result)})
        return result

    def complete_from_host_verifier(self, status):
        if not self.committed or status not in ('PASSED', 'FAILED', 'UNKNOWN'):
            raise ValueError('verification requires a committed state and explicit host decision')
        self.verification = status

    def close(self):
        if not self.closed:
            if not self.committed:
                self.agent.call('abort_transaction')
            self.agent.close()
            self.closed = True
