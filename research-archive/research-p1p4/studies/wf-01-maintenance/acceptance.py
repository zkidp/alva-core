#!/usr/bin/env python3
"""Independent black-box cache oracle (not independent authorship/model eval).

No imports from ALVA or application tests; predicts rebuilds from nested public
input tuples, never reproduces the application's serialization/hash formula.
"""
import argparse
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True)
    args = ap.parse_args()
    rng = random.Random(4101)
    names = ["a", "b", "c", "d", "e"]
    sources = {n: n for n in names}
    configs = {n: b"default" for n in names}
    deps = {"a": [], "b": ["a"], "c": ["b"], "d": ["b"], "e": []}
    previous = {}
    previous_outputs = {}
    checks = 0
    with tempfile.TemporaryDirectory(prefix="wf01-oracle-") as temp:
        root = Path(temp)
        for d in ("src", "manifest", "config"):
            (root / d).mkdir()
        for step in range(50):
            if step:
                node = rng.choice(names)
                operation = step % 4
                if operation == 0:
                    configs[node] = rng.choice([b"default", b"release", b"", b"debug\n"])
                elif operation == 1:
                    sources[node] = f"{node}-{step}"
                elif operation == 2:
                    # Restrict edges to earlier names: an independently known DAG.
                    deps[node] = [n for n in names[:names.index(node)] if rng.randrange(2)]
                # operation 3 deliberately changes nothing (restart cache).
            signatures = {}
            for n in names:
                signatures[n] = (sources[n], configs[n], tuple((d, signatures[d]) for d in sorted(deps[n])))
                (root / "src" / n).write_text(sources[n])
                (root / "config" / n).write_bytes(configs[n])
                (root / "manifest" / n).write_text(",".join(deps[n]))
            wanted = {n: "CACHED" if previous.get(n) == signatures[n] else "BUILT" for n in names}
            env = dict(os.environ, ALVA_BUILD_ROOT=str(root))
            env.pop("ALVA_FAILPOINT", None)
            p = subprocess.run([args.exe], env=env, capture_output=True, text=True, timeout=30)
            assert p.returncode == 0, (step, p.stdout, p.stderr)
            observed = dict(line.split() for line in p.stdout.splitlines() if line.strip())
            assert observed == wanted, (step, wanted, observed)
            current_outputs = {n: (root / "out" / n).read_bytes() for n in names}
            for n in names:
                if n in previous:
                    assert (current_outputs[n] == previous_outputs[n]) == (signatures[n] == previous[n]), (step, n)
                checks += 1
            previous, previous_outputs = signatures, current_outputs
    print(json.dumps({"status": "PASS", "fresh_process_builds": 50,
                      "package_decisions": checks, "oracle": "nested_public_input_tuples",
                      "separate_model_calls": 0}))


if __name__ == "__main__":
    main()
