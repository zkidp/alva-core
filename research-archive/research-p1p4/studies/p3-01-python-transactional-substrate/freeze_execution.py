"""Create the public, hash-bound P3-01 execution freeze after G1 passes."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
PROTOTYPE_COMMIT = "e463494cf"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", str(RESEARCH), *args], text=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--private-root", type=Path, required=True)
    args = ap.parse_args()
    prototype = git("rev-parse", PROTOTYPE_COMMIT)
    g1 = json.loads((HERE / "G1-VALIDATION.json").read_text(encoding="utf-8"))
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    if g1["status"] != "PASS" or g1["model_generation_calls"] != 0:
        raise SystemExit("G1_NOT_PASS")
    private_manifest = args.private_root / "G1-FREEZE-MANIFEST.json"
    public_manifest = json.loads((HERE / "PRIVATE-TASK-MANIFEST.json").read_text(encoding="utf-8"))
    if sha(private_manifest) != public_manifest["aggregate_private_freeze_manifest_sha256"]:
        raise SystemExit("PRIVATE_FREEZE_MISMATCH")
    relative = [
        "studies/p3-01-python-transactional-substrate/CONFIG.json",
        "studies/p3-01-python-transactional-substrate/G1-VALIDATION.json",
        "studies/p3-01-python-transactional-substrate/OUTCOME-DEFINITIONS.json",
        "studies/p3-01-python-transactional-substrate/PRIVATE-TASK-MANIFEST.json",
        "studies/p3-01-python-transactional-substrate/RUNTIME-FREEZE.json",
        "studies/p3-01-python-transactional-substrate/SYSTEM-PROMPT.txt",
        "studies/p3-01-python-transactional-substrate/TOOL-SCHEMA-MANIFEST.json",
        "studies/p3-01-python-transactional-substrate/p3_workbench.py",
        "studies/p3-01-python-transactional-substrate/run_slot.py",
        "studies/p3-01-python-transactional-substrate/transactional_substrate.py",
        "studies/cl-pilot-01-host-repair-01/host_repair.py",
        "studies/wf-02-common-workflow-repair/budget.py",
    ]
    bindings = {name: {"sha256": sha(RESEARCH / name), "utf8_bytes": (RESEARCH / name).stat().st_size}
                for name in relative}
    value = {
        "schema": "alva.p3-01.execution-freeze.v1",
        "status": "FROZEN_PASS",
        "research_start": config["research_start"],
        "prototype_commit": prototype,
        "freeze_parent": git("rev-parse", "HEAD"),
        "branch": config["branch"],
        "runtime": {
            "implementation": platform.python_implementation(),
            "version": platform.python_version(),
            "executable_sha256": sha(Path(sys.executable)),
            "minimum": ">=3.11",
        },
        "research_bindings": bindings,
        "runner_sha256": bindings["studies/p3-01-python-transactional-substrate/run_slot.py"]["sha256"],
        "system_prompt_sha256": bindings["studies/p3-01-python-transactional-substrate/SYSTEM-PROMPT.txt"]["sha256"],
        "response_delivery_action_drain_sha256": bindings["studies/cl-pilot-01-host-repair-01/host_repair.py"]["sha256"],
        "aggregate_private_freeze_manifest_sha256": sha(private_manifest),
        "tool_schema_manifest_sha256": bindings["studies/p3-01-python-transactional-substrate/TOOL-SCHEMA-MANIFEST.json"]["sha256"],
        "execution_order": config["execution_order"],
        "limits": config["limits"],
        "model": config["model"],
        "reasoning": config["reasoning"],
        "automatic_retry": False,
        "replacement_run": False,
        "extra_run": False,
        "model_generation_calls_before_freeze": 0,
    }
    encoded = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")
    (HERE / "P3-01-EXECUTION-FREEZE.json").write_bytes(encoded)
    (HERE / "EXECUTION-FREEZE.json").write_bytes(encoded)
    print(json.dumps({"status": value["status"], "prototype_commit": prototype,
                      "freeze_sha256": hashlib.sha256(encoded).hexdigest()}, indent=2))


if __name__ == "__main__":
    main()
