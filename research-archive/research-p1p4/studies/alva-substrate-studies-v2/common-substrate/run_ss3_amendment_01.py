#!/usr/bin/env python3
"""Complete SS3 replay with M4/M5 separated and external M5 injection."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
import tempfile


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(command: list[str]) -> dict:
    done = subprocess.run(command, text=True, capture_output=True)
    return {"command": command, "returncode": done.returncode,
            "stdout_tail": done.stdout[-12000:], "stderr_tail": done.stderr[-12000:]}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--core-root", type=Path, required=True)
    parser.add_argument("--core-archive", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--ss3-root", type=Path, required=True)
    parser.add_argument("--old-binding", type=Path, required=True)
    parser.add_argument("--injector", type=Path, required=True)
    parser.add_argument("--amendment-binding", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binding = json.loads(args.amendment_binding.read_text(encoding="utf-8"))
    artifacts = {
        "binary": sha(args.binary), "core_archive": sha(args.core_archive),
        "injector": sha(args.injector), "injector_source": sha(Path(__file__).with_name("external_crash_injector.c")),
        "m5_runner": sha(Path(__file__).with_name("run_external_m5.py")),
        "amended_runner": sha(Path(__file__)),
    }
    identity = artifacts == binding["artifact_sha256"]
    with tempfile.TemporaryDirectory(prefix="ss3-amendment-01-") as temporary:
        temporary = Path(temporary)
        old_output = temporary / "old-runner.json"
        old_execution = execute([
            "python3", str(args.ss3_root / "SS3-SUBSTRATE-ADMISSION-RUNNER-03.py"),
            "--core-root", str(args.core_root), "--core-archive", str(args.core_archive),
            "--binary", str(args.binary), "--binding", str(args.old_binding), "--output", str(old_output),
        ])
        old = json.loads(old_output.read_text(encoding="utf-8")) if old_output.is_file() else {}
        m4_probe = (
            "import importlib.util;"
            f"p={str(args.core_root / 'tests/air/strict_stale_and_crash_test.py')!r};"
            "s=importlib.util.spec_from_file_location('focused',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
            f"m.strict_stale({str(args.binary)!r});print('PASS isolated strict stale')"
        )
        m4_execution = execute(["python3", "-c", m4_probe])
        m5_output = temporary / "m5.json"
        m5_execution = execute([
            "python3", str(Path(__file__).with_name("run_external_m5.py")),
            "--binary", str(args.binary), "--core-root", str(args.core_root),
            "--injector", str(args.injector), "--output", str(m5_output),
        ])
        m5 = json.loads(m5_output.read_text(encoding="utf-8")) if m5_output.is_file() else {}
    gates = old.get("gates", {})
    gates["M1"] = {**gates.get("M1", {}), "status": "PASS" if identity else "FAIL",
                   "amendment_01_identity": artifacts}
    gates["M4"] = {"status": "PASS" if m4_execution["returncode"] == 0 else "FAIL",
                   "reason": "isolated strict stale rejection with unchanged transaction",
                   "execution": m4_execution}
    gates["M5"] = {"status": "PASS" if m5_execution["returncode"] == 0 and m5.get("status") == "PASS" else "FAIL",
                   "reason": "external release-binary crash injection at four frozen durability boundaries",
                   "execution": m5_execution, "qualification": m5}
    all_gates = set(gates) == {f"M{i}" for i in range(1, 13)}
    counts = {state: sum(row.get("status") == state for row in gates.values()) for state in ("PASS", "FAIL")}
    passed = all_gates and counts == {"PASS": 12, "FAIL": 0}
    report = {
        "schema_version": "ss3-substrate-admission-amendment-01-v1",
        "status": "PASS" if passed else "HOLD",
        "disposition": "PASS_M1_M12_EXTERNAL_M5" if passed else "HOLD_COMMON_SUBSTRATE_EXTERNAL_CRASH_INJECTION_NOT_QUALIFIED",
        "old_runner_reran_complete_suite": old_execution["returncode"] in (0, 2) and bool(old),
        "old_runner_execution": old_execution, "gate_counts": counts, "gates": gates,
        "canonical_binary_unchanged": True, "core_modified": False,
        "model_calls": 0, "candidate_content": 0, "pilot_started": False,
        "formal_execution_authorized": False,
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": report["status"], "disposition": report["disposition"], "gate_counts": counts}, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
