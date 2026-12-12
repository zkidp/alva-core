#!/usr/bin/env python3
"""Qualify M5 using an external release-binary crash injector."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

BOUNDARIES = ("after_generation_fsync", "after_generation_replace", "after_current_fsync", "after_current_replace")


def load_helpers(core: Path):
    path = core / "tests" / "air" / "strict_stale_and_crash_test.py"
    spec = importlib.util.spec_from_file_location("ss3_focused", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def metadata_consistent(project: Path) -> bool:
    store = project / "alva-air"
    lines = (store / "current").read_text(encoding="utf-8").splitlines()
    return len(lines) >= 2 and lines[0].isdigit() and len(lines[1]) == 64 and (store / f"gen-{lines[0]}.air").is_file()


def committed_snapshot(helper, binary: str, core: Path, value: str, env: dict | None = None):
    with tempfile.TemporaryDirectory(prefix="m5-control-") as temporary:
        project = Path(temporary) / "project"
        shutil.copytree(core / "tests" / "project", project)
        manifest = project / "alva.toml"
        helper.initialize(binary, manifest, Path(temporary) / "initial-export")
        agent = helper.Agent(binary, env)
        helper.mutate(agent, manifest, value)
        committed = agent.call("commit_transaction")
        assert committed["ok"], committed
        agent.close()
        check = subprocess.run([binary, "project", "check", str(manifest), "--json"], capture_output=True, text=True)
        return helper.authoritative_snapshot(binary, manifest), check.returncode, metadata_consistent(project)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--core-root", type=Path, required=True)
    parser.add_argument("--injector", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binary, core, injector = str(args.binary.resolve()), args.core_root.resolve(), args.injector.resolve()
    helper = load_helpers(core)
    normal = committed_snapshot(helper, binary, core, "disabled-control")
    disabled_env = {**os.environ, "LD_PRELOAD": str(injector), "ALVA_EXTERNAL_CRASH_BOUNDARY": "disabled"}
    disabled = committed_snapshot(helper, binary, core, "disabled-control", disabled_env)
    control = {"normal_equals_disabled": normal == disabled, "normal": normal, "disabled": disabled}
    cases = []
    for boundary in BOUNDARIES:
        with tempfile.TemporaryDirectory(prefix=f"external-m5-{boundary}-") as temporary:
            temporary = Path(temporary)
            expected = temporary / "expected"
            shutil.copytree(core / "tests" / "project", expected)
            expected_manifest = expected / "alva.toml"
            helper.initialize(binary, expected_manifest, temporary / "expected-export")
            old = helper.authoritative_snapshot(binary, expected_manifest)
            expected_agent = helper.Agent(binary)
            helper.mutate(expected_agent, expected_manifest, f"crash-{boundary}")
            assert expected_agent.call("commit_transaction")["ok"]
            expected_agent.close()
            new = helper.authoritative_snapshot(binary, expected_manifest)

            project = temporary / "project"
            shutil.copytree(core / "tests" / "project", project)
            manifest = project / "alva.toml"
            helper.initialize(binary, manifest, temporary / "initial-export")
            marker = temporary / "marker.txt"
            env = {**os.environ, "LD_PRELOAD": str(injector),
                   "ALVA_EXTERNAL_CRASH_BOUNDARY": boundary,
                   "ALVA_EXTERNAL_CRASH_STORE": str(project / "alva-air"),
                   "ALVA_EXTERNAL_CRASH_MARKER": str(marker)}
            agent = helper.Agent(binary, env)
            helper.mutate(agent, manifest, f"crash-{boundary}")
            assert agent.process.stdin
            agent.process.stdin.write(json.dumps({"tool": "commit_transaction"}) + "\n")
            agent.process.stdin.flush()
            try:
                agent.process.wait(timeout=10)
                timed_out = False
            except subprocess.TimeoutExpired:
                timed_out = True
                agent.process.kill(); agent.process.wait()
            marker_value = marker.read_text(encoding="utf-8").strip() if marker.is_file() else None
            check = subprocess.run([binary, "project", "check", str(manifest), "--json"], capture_output=True, text=True)
            actual = helper.authoritative_snapshot(binary, manifest)
            cases.append({
                "boundary": boundary, "process_exit_code": agent.process.returncode,
                "timed_out": timed_out, "marker": marker_value,
                "state": "OLD" if actual == old else "NEW" if actual == new else "THIRD",
                "project_check_returncode": check.returncode,
                "metadata_consistent": metadata_consistent(project),
                "pass": not timed_out and agent.process.returncode == 86 and marker_value == boundary
                        and actual in (old, new) and check.returncode == 0 and metadata_consistent(project),
            })
    passed = control["normal_equals_disabled"] and all(row["pass"] for row in cases)
    report = {"schema_version": "ss3-external-m5-qualification-v1", "status": "PASS" if passed else "FAIL",
              "no_injection_control": control, "cases": cases, "model_calls": 0}
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
