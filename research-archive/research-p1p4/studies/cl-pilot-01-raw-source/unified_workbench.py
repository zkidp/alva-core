"""Identical seven-tool model surface for the CL-PILOT-01 language hosts."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


READ_MIN = 1
READ_MAX = 100
TOOLS = ("revision", "read", "search", "edit", "check", "test")
IGNORED = {".git", "__pycache__", ".pytest_cache", "out", "state", "tmp", "target", "alva-air"}


def parameters(name):
    revision = {"revision": {"type": "string", "description": "current source revision"}}
    values = {
        "revision": {},
        "read": {**revision, "path": {"type": "string"},
                 "start_line": {"type": "integer", "minimum": 1},
                 "line_count": {"type": "integer", "minimum": READ_MIN, "maximum": READ_MAX}},
        "search": {**revision, "text": {"type": "string"}},
        "edit": {**revision, "path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}},
        "check": revision,
        "test": revision,
    }[name]
    return {"type": "object", "properties": values,
            "required": [key for key in values if key not in {"start_line", "line_count"}],
            "additionalProperties": False}


def tools():
    result = [{"type": "function", "name": name,
               "description": f"Revision-bound source workbench {name}.",
               "parameters": parameters(name), "strict": False} for name in TOOLS]
    result.append({"type": "function", "name": "finish",
                   "description": "End the run; independent host verification decides correctness.",
                   "parameters": {"type": "object", "properties": {"text": {"type": "string"}},
                                  "required": ["text"], "additionalProperties": False}, "strict": False})
    return result


class Rejected(Exception):
    def __init__(self, code, **details):
        super().__init__(code)
        self.code, self.details = code, details


class Workbench:
    def __init__(self, language, project, trusted, task, binary=None, output=None, launcher=None):
        self.language = language
        self.project = Path(project).resolve()
        self.trusted = Path(trusted).resolve()
        self.task = task
        self.binary = Path(binary).resolve() if binary else None
        self.output = Path(output).resolve()
        self.launcher = launcher
        if self.output.is_relative_to(self.project) or self.trusted.is_relative_to(self.project):
            raise Rejected("HOST_PATH_MUST_BE_OUTSIDE_SOURCE")

    def source_paths(self):
        return (("alva.toml", ".alva") if self.language == "ALVA" else ("pybuildsys", ".py"))

    def editable(self, path):
        return path == "alva.toml" or path.endswith(".alva") if self.language == "ALVA" else path.endswith(".py")

    def snapshot(self):
        if (self.project / "alva-air").exists():
            raise Rejected("SOURCE_AUTHORITY_REQUIRED_NO_AIR")
        files = {}
        for directory, dirs, names in os.walk(self.project, followlinks=False):
            dirs[:] = sorted(name for name in dirs if name not in IGNORED)
            for name in dirs + names:
                if (Path(directory) / name).is_symlink():
                    raise Rejected("SYMLINK_NOT_ALLOWED")
            for name in sorted(names):
                path = Path(directory) / name
                files[path.relative_to(self.project).as_posix()] = path.read_bytes()
        digest = hashlib.sha256(json.dumps([(name, hashlib.sha256(data).hexdigest())
            for name, data in sorted(files.items())], separators=(",", ":")).encode()).hexdigest()
        return digest, files

    def command(self, arguments, timeout=180, env=None):
        argv = self.launcher(arguments) if self.launcher else list(map(str, arguments))
        started = time.monotonic()
        try:
            process = subprocess.run(argv, cwd=self.project, env=env, text=True,
                                     capture_output=True, timeout=timeout)
            return {"returncode": process.returncode, "stdout": process.stdout,
                    "stderr": process.stderr, "wall_seconds": time.monotonic() - started}
        except (OSError, subprocess.TimeoutExpired) as error:
            return {"infrastructure_error": type(error).__name__, "detail": str(error),
                    "wall_seconds": time.monotonic() - started}

    @staticmethod
    def status(result):
        return "INFRASTRUCTURE_HOLD" if "infrastructure_error" in result else ("PASS" if result.get("returncode") == 0 else "FAIL")

    def executable(self):
        if self.language == "Python":
            return self.project / "pybuildsys", None
        self.output.mkdir(parents=True, exist_ok=True)
        build = self.command([self.binary, "project", "build", self.project / "alva.toml",
                              "--test", "--out-dir", self.output])
        if build.get("returncode") != 0:
            return None, build
        return self.output / "buildsys" / "target" / "debug" / "buildsys", build

    def test_suite(self):
        executable, build = self.executable()
        if executable is None or not executable.is_file():
            return {"build": build or {"infrastructure_error": "EXECUTABLE_MISSING"},
                    "task": {"status": "INFRASTRUCTURE_HOLD"},
                    "B1_B11": {"status": "INFRASTRUCTURE_HOLD"},
                    "C1_C11": {"status": "INFRASTRUCTURE_HOLD"}}
        commands = {
            "task": [sys.executable, self.trusted / "acceptance.py", "--exe", executable, "--task", self.task],
            "B1_B11": [sys.executable, self.trusted / "build_cases.py", "--exe", executable],
            "C1_C11": [sys.executable, self.trusted / "config_cases.py", "--exe", executable],
        }
        result = {"build": build or {"returncode": 0}}
        for label, command in commands.items():
            row = self.command(command)
            row["status"] = self.status(row)
            result[label] = row
        return result

    def handle(self, request):
        started = time.monotonic()
        revision = None
        try:
            if not isinstance(request, dict):
                raise Rejected("REQUEST_MUST_BE_OBJECT")
            tool = request.get("tool")
            if tool not in TOOLS:
                raise Rejected("TOOL_NOT_ALLOWED")
            fields = {"tool"} | set(parameters(tool)["properties"])
            if set(request) - fields:
                raise Rejected("UNKNOWN_ARGUMENT", arguments=sorted(set(request) - fields))
            revision, files = self.snapshot()
            if tool != "revision" and request.get("revision") != revision:
                raise Rejected("STALE_SOURCE_REVISION")
            if tool == "revision":
                result = {"files": sorted(files)}
            elif tool == "read":
                path = request["path"]
                if path not in files:
                    raise Rejected("PATH_NOT_FOUND", path=path)
                lines = files[path].decode("utf-8").splitlines(keepends=True)
                start, count = request.get("start_line", 1), request.get("line_count", 100)
                invalid = {}
                if type(start) is not int or not 1 <= start <= max(1, len(lines)):
                    invalid["start_line"] = start
                if type(count) is not int or not READ_MIN <= count <= READ_MAX:
                    invalid["line_count"] = count
                if invalid:
                    raise Rejected("INVALID_READ_RANGE", invalid_arguments=invalid,
                        legal_range={"start_line": {"minimum": 1, "maximum": max(1, len(lines))},
                                     "line_count": {"minimum": READ_MIN, "maximum": READ_MAX}}, total_lines=len(lines))
                selected = lines[start - 1:start - 1 + count]
                end = start + len(selected) - 1 if selected else None
                eof = not selected or end == len(lines)
                result = {"text": "".join(selected), "requested_range": {"start_line": start, "line_count": count},
                          "actual_range": {"start_line": start if selected else None, "end_line": end, "line_count": len(selected)},
                          "total_lines": len(lines), "eof": eof, "next_start_line": None if eof else end + 1}
            elif tool == "search":
                result = [{"path": path, "line": number, "text": line}
                          for path, data in sorted(files.items())
                          for number, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1)
                          if request["text"] in line]
            elif tool == "edit":
                path, old, new = request["path"], request["old"], request["new"]
                target = (self.project / path).resolve()
                if not target.is_relative_to(self.project) or target == self.project:
                    raise Rejected("PATH_ESCAPE")
                if not self.editable(path) or any(part in IGNORED for part in Path(path).parts):
                    raise Rejected("EDIT_PATH_NOT_ALLOWED")
                if path in files:
                    text = files[path].decode("utf-8")
                    if not old or text.count(old) != 1:
                        raise Rejected("EXACT_UNIQUE_MATCH_REQUIRED")
                    data = text.replace(old, new, 1).encode("utf-8")
                else:
                    if old or target.exists():
                        raise Rejected("NEW_FILE_REQUIRES_EMPTY_OLD")
                    data = new.encode("utf-8")
                if self.snapshot()[0] != revision:
                    raise Rejected("SOURCE_CHANGED_DURING_OPERATION")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                revision = self.snapshot()[0]
                result = {"written": path}
            elif tool == "check":
                if self.language == "ALVA":
                    result = self.command([self.binary, "project", "check", self.project / "alva.toml", "--json"])
                else:
                    result = self.command([sys.executable, "-c", "import pybuild.main, pybuild.engine, pybuild.store"],
                                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            else:
                result = self.test_suite()
            if self.snapshot()[0] != revision:
                raise Rejected("SOURCE_CHANGED_DURING_OPERATION")
            return {"ok": True, "source_revision": revision, "result": result,
                    "accounting": {"wall_seconds": time.monotonic() - started}}
        except Rejected as error:
            if revision is None:
                try:
                    revision = self.snapshot()[0]
                except Exception:
                    pass
            return {"ok": False, "source_revision": revision, "result": {"error": error.code, **error.details},
                    "accounting": {"wall_seconds": time.monotonic() - started}}
