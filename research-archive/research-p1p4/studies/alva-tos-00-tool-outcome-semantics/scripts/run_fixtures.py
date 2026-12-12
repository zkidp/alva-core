"""Run deterministic, zero-model fixtures against bound public framework checkouts."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
DEFAULT_CORPUS = Path(r"%USERPROFILE%\Desktop\alva-repos\_tos00-corpus")
EXPECTED = {
    "mini-swe-agent": "04d809ceab9df28f9adaed044884180159172930",
    "swe-agent": "3ea751c087f32b16e039a2233dd6eefecef325d5",
    "cline": "82b8e1fa0471f728e3d9540fd19aa063e2049497",
}


def git_head(path: Path) -> str:
    return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, text=True, capture_output=True).stdout.strip()


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def run_mini(corpus: Path) -> list[dict]:
    sys.path.insert(0, str(corpus / "mini-swe-agent" / "src"))
    from minisweagent.environments.local import LocalEnvironment

    cases = []
    with tempfile.TemporaryDirectory(prefix="tos00-mini-") as raw:
        root = Path(raw)
        target = root / "target.txt"
        other = root / "other.txt"
        env = LocalEnvironment(config_class=__import__("minisweagent.environments.local", fromlist=["LocalEnvironmentConfig"]).LocalEnvironmentConfig, cwd=str(root), timeout=30)

        def execute(case_id: str, initial: str, code: str, postcondition, category="shell_command", other_initial=None):
            target.write_text(initial, encoding="utf-8")
            if other_initial is not None:
                other.write_text(other_initial, encoding="utf-8")
            command = subprocess.list2cmdline([sys.executable, "-c", code])
            result = env.execute({"command": command})
            final = target.read_text(encoding="utf-8")
            normalized_command = command.replace(str(root), "<TMP>").replace(str(root).replace("\\", "\\\\"), "<TMP>")
            row = {"id": case_id, "category": category, "request": normalized_command, "actual_tool_result": result, "initial_state": {"target.txt": initial}, "final_state": {"target.txt": final}, "request_postcondition_holds": bool(postcondition(final))}
            if other_initial is not None:
                row["initial_state"]["other.txt"] = other_initial
                row["final_state"]["other.txt"] = other.read_text(encoding="utf-8")
            cases.append(row)

        p = repr(str(target))
        execute("MINI-A-APPLIED", "alpha\n", f"from pathlib import Path; p=Path({p}); p.write_text(p.read_text().replace('alpha','beta'))", lambda x: x == "beta\n")
        execute("MINI-B-ALREADY", "beta\n", f"from pathlib import Path; p=Path({p}); p.write_text(p.read_text().replace('alpha','beta'))", lambda x: x == "beta\n")
        execute("MINI-C-UNRESOLVED", "gamma\n", f"from pathlib import Path; p=Path({p}); p.write_text(p.read_text().replace('alpha','beta'))", lambda x: "beta" in x)
        execute("MINI-D-PARTIAL", "alpha\n", f"from pathlib import Path; p=Path({p}); p.write_text('beta\\n'); raise SystemExit(7)", lambda x: x == "beta\ngamma\n")
        execute("MINI-E-STALE", "concurrent\n", f"from pathlib import Path; p=Path({p}); p.write_text('beta\\n')", lambda x: x == "beta\n")
        execute("MINI-F-CONFLICT", "alpha alpha\n", "raise SystemExit(9)", lambda x: x == "beta beta\n")
        execute("MINI-G-TASK-OPEN", "alpha\n", f"from pathlib import Path; p=Path({p}); p.write_text('beta\\n')", lambda x: x == "beta\n", other_initial="unchanged")
    return cases


def run_swe(corpus: Path) -> list[dict]:
    script = corpus / "swe-agent" / "tools" / "edit_anthropic" / "bin" / "str_replace_editor"
    registry = corpus / "swe-agent" / "tools" / "registry" / "lib"
    cases = []
    with tempfile.TemporaryDirectory(prefix="tos00-swe-") as raw:
        root = Path(raw)
        target = root / "target.txt"
        state_file = root / "registry.json"
        state_file.write_text("{}", encoding="utf-8")
        env = os.environ.copy()
        env["PYTHONPATH"] = str(registry)
        env["SWE_AGENT_ENV_FILE"] = str(state_file)

        def execute(case_id: str, initial: str, old: str, new: str, broader=False):
            target.write_text(initial, encoding="utf-8")
            other = root / "other.txt"
            if broader:
                other.write_text("unchanged", encoding="utf-8")
            cp = subprocess.run([sys.executable, str(script), "str_replace", str(target), "--old_str", old, "--new_str", new], text=True, capture_output=True, env=env)
            final = target.read_text(encoding="utf-8")
            row = {"id": case_id, "category": "file_edit_replace", "request": {"command": "str_replace", "path": "target.txt", "old_str": old, "new_str": new}, "actual_tool_result": {"returncode": cp.returncode, "stdout": cp.stdout.replace(str(root), "<TMP>"), "stderr": cp.stderr.replace(str(root), "<TMP>")}, "initial_state": {"target.txt": initial}, "final_state": {"target.txt": final}, "request_postcondition_holds": new in final and old not in final}
            if broader:
                row["initial_state"]["other.txt"] = "unchanged"
                row["final_state"]["other.txt"] = other.read_text(encoding="utf-8")
            cases.append(row)

        execute("SWE-A-APPLIED", "alpha\n", "alpha", "beta")
        execute("SWE-B-ALREADY", "beta\n", "alpha", "beta")
        execute("SWE-C-UNRESOLVED", "gamma\n", "alpha", "beta")
        execute("SWE-E-STALE", "concurrent\n", "alpha", "beta")
        execute("SWE-F-CONFLICT", "alpha alpha\n", "alpha", "beta")
        execute("SWE-G-TASK-OPEN", "alpha\n", "alpha", "beta", broader=True)
    return cases


def run_cline(corpus: Path) -> list[dict]:
    fixture = STUDY / "fixtures" / "cline_executor_fixture.ts"
    npx = shutil.which("npx.cmd") or shutil.which("npx")
    if npx is None:
        raise RuntimeError("npx executable not found")
    cp = subprocess.run([npx, "--yes", "tsx", str(fixture), str(corpus)], check=True, text=True, capture_output=True)
    raw = json.loads(cp.stdout)["cases"]
    return [{"id": row["id"], "category": row["category"], "request": row["request"], "actual_tool_result": {"success": row["exposed_success"], "content": row["exposed_result"]}, "final_state": row["final_state"]} for row in raw]


def main() -> int:
    corpus = Path(os.environ.get("TOS00_CORPUS_ROOT", DEFAULT_CORPUS))
    actual = {name: git_head(corpus / name) for name in EXPECTED}
    if actual != EXPECTED:
        raise SystemExit(f"corpus commit mismatch: {actual}")
    results = {"schema": "alva.tos00.executable-fixtures.raw.v1", "provider_model_calls": 0, "framework_commits": actual, "frameworks": {"mini-SWE-agent": run_mini(corpus), "SWE-agent": run_swe(corpus), "Cline": run_cline(corpus)}}
    output = STUDY / "EXECUTABLE-FIXTURES-RAW.json"
    output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS", "frameworks": 3, "fixtures": sum(len(v) for v in results["frameworks"].values()), "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
