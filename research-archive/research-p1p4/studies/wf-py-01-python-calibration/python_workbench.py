"""Revision-bound source workbench for the Python calibration fixture."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


READ_MIN = 1
READ_MAX = 100
IGNORED = {".git", "__pycache__", ".pytest_cache", "out", "state", "tmp"}
TOOLS = ("revision", "read", "search", "edit", "check", "test")


def parameters(name):
    common = {"revision": {"type": "string", "description": "current source revision"}}
    properties = {
        "revision": {},
        "read": {**common,
                 "path": {"type": "string"},
                 "start_line": {"type": "integer", "minimum": 1},
                 "line_count": {"type": "integer", "minimum": READ_MIN, "maximum": READ_MAX}},
        "search": {**common, "text": {"type": "string"}},
        "edit": {**common, "path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}},
        "check": common,
        "test": common,
    }[name]
    required = [key for key in properties if key not in {"start_line", "line_count"}]
    return {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


def tools():
    values = []
    for name in TOOLS:
        values.append({"type": "function", "name": name,
                       "description": f"Python source workbench {name}; use the current revision.",
                       "parameters": parameters(name), "strict": False})
    values.append({"type": "function", "name": "finish",
                   "description": "End the run; independent host verification decides correctness.",
                   "parameters": {"type": "object", "properties": {"text": {"type": "string"}},
                                  "required": ["text"], "additionalProperties": False}, "strict": False})
    return values


class Rejected(Exception):
    def __init__(self, code, **details):
        super().__init__(code)
        self.code = code
        self.details = details


class Workbench:
    def __init__(self, project, trusted, launcher=None):
        self.project = Path(project).resolve()
        self.trusted = Path(trusted).resolve()
        self.launcher = launcher

    def snapshot(self):
        files = {}
        for directory, dirs, names in os.walk(self.project, followlinks=False):
            dirs[:] = sorted(name for name in dirs if name not in IGNORED)
            for name in dirs + names:
                if (Path(directory) / name).is_symlink():
                    raise Rejected("SYMLINK_NOT_ALLOWED")
            for name in sorted(names):
                path = Path(directory) / name
                files[path.relative_to(self.project).as_posix()] = path.read_bytes()
        digest = hashlib.sha256(json.dumps(
            [(name, hashlib.sha256(data).hexdigest()) for name, data in sorted(files.items())],
            separators=(",", ":"),
        ).encode()).hexdigest()
        return digest, files

    def command(self, arguments, timeout=180, env=None):
        argv = self.launcher(arguments) if self.launcher else arguments
        started = time.monotonic()
        try:
            process = subprocess.run(argv, cwd=self.project, env=env, text=True,
                                     capture_output=True, timeout=timeout)
            return {"returncode": process.returncode, "stdout": process.stdout,
                    "stderr": process.stderr, "wall_seconds": time.monotonic() - started}
        except (OSError, subprocess.TimeoutExpired) as error:
            return {"infrastructure_error": type(error).__name__, "detail": str(error),
                    "wall_seconds": time.monotonic() - started}

    def _tests(self):
        executable = self.project / "pybuildsys"
        cases = []
        for label, script, extra in (
            ("W02-1", "acceptance.py", ["--task", "W02-1"]),
            ("B1_B11", "build_cases.py", []),
            ("C1_C11", "config_cases.py", []),
        ):
            result = self.command([sys.executable, str(self.trusted / script), "--exe", str(executable), *extra])
            result["status"] = "PASS" if result.get("returncode") == 0 else "FAIL"
            cases.append((label, result))
        return dict(cases)

    def handle(self, request):
        started = time.monotonic()
        tool = request.get("tool") if isinstance(request, dict) else None
        revision = None
        try:
            if not isinstance(request, dict):
                raise Rejected("REQUEST_MUST_BE_OBJECT")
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
                start_line = request.get("start_line", 1)
                line_count = request.get("line_count", 100)
                lines = files[path].decode("utf-8").splitlines(keepends=True)
                maximum_start = max(1, len(lines))
                invalid = {}
                if type(start_line) is not int or not 1 <= start_line <= maximum_start:
                    invalid["start_line"] = start_line
                if type(line_count) is not int or not READ_MIN <= line_count <= READ_MAX:
                    invalid["line_count"] = line_count
                if invalid:
                    raise Rejected("INVALID_READ_RANGE", invalid_arguments=invalid,
                                   legal_range={"start_line": {"minimum": 1, "maximum": maximum_start},
                                                "line_count": {"minimum": READ_MIN, "maximum": READ_MAX}},
                                   total_lines=len(lines))
                selected = lines[start_line - 1:start_line - 1 + line_count]
                end = start_line + len(selected) - 1 if selected else None
                eof = not selected or end == len(lines)
                result = {"text": "".join(selected),
                          "requested_range": {"start_line": start_line, "line_count": line_count},
                          "actual_range": {"start_line": start_line if selected else None,
                                           "end_line": end, "line_count": len(selected)},
                          "total_lines": len(lines), "eof": eof,
                          "next_start_line": None if eof else end + 1}
            elif tool == "search":
                result = [{"path": path, "line": ordinal, "text": line}
                          for path, data in sorted(files.items())
                          for ordinal, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1)
                          if request["text"] in line]
            elif tool == "edit":
                path, old, new = request["path"], request["old"], request["new"]
                target = (self.project / path).resolve()
                if not target.is_relative_to(self.project) or target == self.project:
                    raise Rejected("PATH_ESCAPE")
                if not (path.endswith(".py") or path == "pyproject.toml") or any(part in IGNORED for part in Path(path).parts):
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
                env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
                result = self.command([sys.executable, "-c", "import pybuild.main, pybuild.engine, pybuild.store"], env=env)
            else:
                result = self._tests()
            return {"ok": True, "source_revision": revision, "result": result,
                    "accounting": {"wall_seconds": time.monotonic() - started}}
        except Rejected as error:
            if revision is None:
                try:
                    revision = self.snapshot()[0]
                except Exception:
                    pass
            return {"ok": False, "source_revision": revision,
                    "result": {"error": error.code, **error.details},
                    "accounting": {"wall_seconds": time.monotonic() - started}}
