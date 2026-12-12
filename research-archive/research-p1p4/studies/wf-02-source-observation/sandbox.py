"""Linux per-run filesystem/network boundary for generated code and Cargo."""
from pathlib import Path
import shutil


class Sandbox:
    def __init__(self, project, binary, outputs, trusted, cargo):
        self.project, self.binary = Path(project), Path(binary)
        self.outputs, self.trusted, self.cargo = [Path(p) for p in outputs], Path(trusted), Path(cargo)
        self.cargo.mkdir()
        shutil.copytree('/root/.cargo/registry', self.cargo/'registry')
        for p in self.outputs: p.mkdir()

    def wrap(self, args):
        command = ['bwrap', '--die-with-parent', '--unshare-all', '--new-session',
                   '--ro-bind', '/usr', '/usr', '--ro-bind', '/lib', '/lib',
                   '--ro-bind', '/lib64', '/lib64', '--symlink', '/usr/bin', '/bin',
                   '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp',
                   '--dir', '/etc', '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
                   '--ro-bind', '/etc/alternatives', '/etc/alternatives',
                   '--ro-bind', '/root/.rustup', '/root/.rustup',
                   '--ro-bind', '/root/.cargo/bin', '/root/.cargo/bin',
                   '--ro-bind', str(self.binary), str(self.binary),
                   '--bind', str(self.project), str(self.project),
                   '--ro-bind', str(self.trusted), str(self.trusted),
                   '--bind', str(self.cargo), '/cargo',
                   '--setenv', 'CARGO_HOME', '/cargo', '--setenv', 'RUSTUP_HOME', '/root/.rustup',
                   '--setenv', 'CARGO_NET_OFFLINE', 'true', '--setenv', 'HOME', '/tmp',
                   '--setenv', 'PATH', '/root/.cargo/bin:/usr/bin:/bin',
                   '--chdir', str(self.project)]
        for p in self.outputs: command += ['--bind', str(p), str(p)]
        return command + ['--', *map(str,args)]
