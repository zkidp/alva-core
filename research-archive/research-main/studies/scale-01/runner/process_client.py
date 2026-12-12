"""Serial local transport to the existing Linux service; no shell or provider."""
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading


class LocalService:
    def __init__(self, config, core, *, timeout=180):
        self.timeout = timeout
        env = {key: os.environ[key] for key in ("PATH", "LANG", "LC_ALL", "SYSTEMROOT", "WINDIR")
               if key in os.environ}
        env["PYTHONUTF8"] = "1"
        self.process = subprocess.Popen([sys.executable, '-B', '-u',
            str(Path(__file__).with_name('stdio_service.py')), '--core', str(core), '--config', str(config)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        self.lines = queue.Queue()
        self.errors = bytearray()
        self.finished = False
        self.last_conflict = False
        def stdout():
            while line := self.process.stdout.readline(2 * 1024**2):
                self.lines.put(line)
            self.lines.put(None)
        def stderr():
            while data := self.process.stderr.read(4096):
                if len(self.errors) < 65536:
                    self.errors.extend(data)
        self.readers = [threading.Thread(target=stdout, daemon=True), threading.Thread(target=stderr, daemon=True)]
        for thread in self.readers:
            thread.start()
        try:
            hello = self._read()
            if hello.get('ready') is not True or not isinstance(hello.get('tools'), list):
                raise RuntimeError('SERVICE_INITIALIZATION_FAILED')
            self.tools = hello['tools']
        except Exception:
            self._terminate()
            raise

    def _read(self):
        try:
            line = self.lines.get(timeout=self.timeout)
        except queue.Empty:
            raise RuntimeError('SERVICE_TIMEOUT_OUTCOME_UNKNOWN') from None
        if line is None or len(line) >= 2 * 1024**2:
            raise RuntimeError('SERVICE_CLOSED_OR_OVERSIZED_RESPONSE')
        return json.loads(line)

    def call(self, name, arguments):
        if self.finished:
            raise RuntimeError('SERVICE_TERMINAL')
        self.process.stdin.write((json.dumps({'name': name, 'arguments': arguments}) + '\n').encode())
        self.process.stdin.flush()
        result = self._read()
        if result.get('hold'):
            raise RuntimeError('SERVICE_INFRASTRUCTURE_HOLD')
        reply = result['content']
        if not isinstance(reply, str):
            raise RuntimeError('SERVICE_INVALID_REPLY_TYPE')
        self.finished = bool(result.get('terminal'))
        self.last_conflict = bool(result.get('conflict'))
        return reply

    def _terminate(self):
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=10)
        self.process.stdin.close()
        for thread in self.readers:
            thread.join(timeout=3)
        self.process.stdout.close()
        self.process.stderr.close()
        if any(thread.is_alive() for thread in self.readers):
            raise RuntimeError('SERVICE_READER_CLEANUP_UNCONFIRMED')

    def close(self):
        try:
            if not self.finished and self.process.poll() is None:
                self.process.stdin.write(b'{"action":"close"}\n')
                self.process.stdin.flush()
                if self._read() != {'closed': True}:
                    raise RuntimeError('SERVICE_CLEANUP_UNCONFIRMED')
            self.process.stdin.close()
            self.process.wait(timeout=10)
            if self.process.returncode:
                raise RuntimeError('SERVICE_ABNORMAL_EXIT')
        finally:
            self._terminate()
