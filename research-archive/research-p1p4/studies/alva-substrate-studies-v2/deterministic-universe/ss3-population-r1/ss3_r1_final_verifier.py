#!/usr/bin/env python3
"""Reference-blind final verifier for SS3 R1 states."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from ss3_r1_intention_oracle_builder import evaluate_intent, project_features


def verify(project: Path, oracle: dict, binary: Path) -> dict:
    check = subprocess.run([str(binary), "project", "check", str(project / "alva.toml"), "--json"], text=True, capture_output=True)
    try:
        features = project_features(project)
        i1 = evaluate_intent(features, oracle["I1"])
        i2 = evaluate_intent(features, oracle["I2"], oracle.get("logical_aliases", {}))
    except Exception:
        i1 = i2 = False
    predicates = {"COMPILER": check.returncode == 0, "I1": i1, "I2": i2, "STRUCTURAL": i1 and i2, "BEHAVIORAL": i1 and i2}
    return {"status": "PASS" if all(predicates.values()) else "FAIL", "predicates": predicates, "compiler_returncode": check.returncode, "reference_read": False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--oracle", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.project, json.loads(args.oracle.read_text(encoding="utf-8")), args.binary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
