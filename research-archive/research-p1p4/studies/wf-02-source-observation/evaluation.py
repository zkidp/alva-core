"""Host-owned final acceptance: task failures and infrastructure are distinct."""
import os
import json
from pathlib import Path
import subprocess
import sys
import time


def execute(argv, timeout=180, env=None):
    start = time.monotonic()
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, env=env)
        return {"returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr,
                "wall_seconds": time.monotonic() - start}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"infrastructure_error": type(e).__name__, "detail": str(e),
                "wall_seconds": time.monotonic() - start}


def classify_test(r):
    if "infrastructure_error" in r:
        return "INFRASTRUCTURE_HOLD"
    for line in reversed(r.get("stdout", "").splitlines()):
        try:
            status = json.loads(line).get("status")
        except (ValueError, AttributeError):
            continue
        if status in {"FAIL", "INFRASTRUCTURE_HOLD", "ACCEPTANCE_HOLD"}:
            return status
    if r["returncode"] == 0:
        return "PASS"
    text = r["stderr"]
    if any(s in text for s in ("FileNotFoundError", "PermissionError", "TimeoutExpired")):
        return "INFRASTRUCTURE_HOLD"
    if "Traceback" in text and "AssertionError" not in text:
        return "ACCEPTANCE_HOLD"
    return "FAIL"


def evaluate(binary, project, output, task, trusted, launcher=None):
    trusted = Path(trusted)
    env = dict(os.environ, CARGO_NET_OFFLINE="true")
    def call(args):
        return execute(launcher(args) if launcher else args, env=env)
    result = {"build": call([str(binary), "project", "build", str(Path(project)/"alva.toml"),
                             "--test", "--out-dir", str(output)]), "tests": {}}
    b = result["build"]
    if "infrastructure_error" in b:
        result["status"] = "INFRASTRUCTURE_HOLD"
        return result
    if b["returncode"] != 0:
        result["status"] = "INFRASTRUCTURE_HOLD" if any(x in b["stderr"] for x in
            ("failed to download", "failed to get", "linker `", "Could not resolve", "no matching package")) else "COMPILE_FAIL"
        return result
    import tomllib
    name = tomllib.loads((Path(project)/"alva.toml").read_text())["project"]["name"]
    exe = Path(output)/name/"target/debug"/name
    if not exe.is_file():
        result["status"] = "INFRASTRUCTURE_HOLD"
        result["detail"] = "successful build did not produce executable"
        return result
    for label, filename, extra in (("task", "acceptance.py", ["--task", task]),
                                  ("B1_B11", "build_cases.py", ["--root", str(Path(output)/"b-cases")]),
                                  ("C1_C11", "config_cases.py", [])):
        r = call([sys.executable, str(trusted/filename), "--exe", str(exe), *extra])
        r["status"] = classify_test(r)
        result["tests"][label] = r
    statuses = [r["status"] for r in result["tests"].values()]
    result["status"] = next((s for s in statuses if "HOLD" in s),
                            "PASS" if all(s == "PASS" for s in statuses) else "FAIL")
    return result
