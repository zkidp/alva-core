"""Recheck the sealed WP2 verifier on the formal Linux namespace executor."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

from integrations.benchmark_runtime_v2.sandbox import LinuxSandbox, SDK

SEAL = "cd1eaabcb53e429fbfd61ef3bcd7e046c7336bc7c3e9d464708629e7f5c87641"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "s1", "alva", "toolchain", "registry", "receipts"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SEAL:
        raise ValueError("Unexpected delivery archive digest")
    sandbox = LinuxSandbox(SDK(args.alva, args.toolchain, args.registry))
    baseline = {f"S1/{f.relative_to(args.s1).as_posix()}": f.read_bytes()
                for f in args.s1.rglob("*") if f.is_file()}
    with zipfile.ZipFile(args.archive) as archive, args.receipts.open("x", encoding="utf-8") as receipts:
        names = list(map(PurePosixPath, archive.namelist()))
        verifier, = (name for name in names if name.name == "verify.py")
        tasks = sorted(name.parent for name in names if name.name == "reference.patch")
        if len(tasks) != 18 or len({task.name for task in tasks}) != 18:
            raise ValueError("Unexpected unique task count")
        for task in tasks:
            files = dict(baseline, **{"verify.py": archive.read(str(verifier))})
            for relative in ("reference.patch", "verifier/behavior.rs", "verifier/negative/wrong.patch"):
                files[f"task/{relative}"] = archive.read(str(task / relative))
            for variant in ("base", "reference", "negative"):
                receipt = sandbox.run(files, [
                    "/usr/bin/python3", "/work/project/verify.py", "/work/project/S1", "/work/project/task",
                    "--variant", variant, "--alva", "/sdk/alva",
                ])
                stdout = receipt["stdout"]["text"]
                passed = receipt["status"] == "EXECUTED" and (
                    (receipt["exit"] == 0 and "test result: ok." in stdout) if variant == "reference"
                    else (receipt["exit"] == 101 and "test result: FAILED." in stdout)
                )
                receipts.write(json.dumps(dict(task=task.name, variant=variant, passed=passed,
                                               receipt=receipt)) + "\n")
                receipts.flush()


if __name__ == "__main__":
    main()
