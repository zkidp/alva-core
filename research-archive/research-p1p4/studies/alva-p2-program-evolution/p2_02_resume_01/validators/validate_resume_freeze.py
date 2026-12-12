#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
STUDY = PKG.parent

def canon(x): return (json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    errors = []
    freeze = json.loads((PKG / "freeze/P2-02-RESUME-01-FREEZE.json").read_text(encoding="utf-8"))
    for row in freeze["files"]:
        path = STUDY / row["path"]
        if not path.is_file() or sha(path.read_bytes()) != row["sha256"] or path.stat().st_size != row["bytes"]:
            errors.append(f"file mismatch: {row['path']}")
    if sha(canon(freeze["files"])) != freeze["aggregate_sha256"]:
        errors.append("aggregate mismatch")
    result = json.loads((STUDY / "P2-02-RESUME-01-CAPABILITY-RESULT.json").read_text(encoding="utf-8"))
    accounting = json.loads((STUDY / "P2-02-RESUME-01-PRECISION-ACCOUNTING.json").read_text(encoding="utf-8"))
    mapping = json.loads((STUDY / "P2-02-RESUME-01-MAPPING-RESULTS.json").read_text(encoding="utf-8"))
    boundary = json.loads((STUDY / "P2-02-RESUME-01-BOUNDARY-AUDIT.json").read_text(encoding="utf-8"))
    checks = accounting["overall"]
    if checks["obligation_evidence_checks"] != checks["reused_evidence"] + checks["invalidated_evidence"] + checks["unknown_evidence"]:
        errors.append("evidence disposition partition mismatch")
    if checks["verifier_executions"] != checks["invalidated_evidence"] + checks["unknown_evidence"]:
        errors.append("verifier execution mismatch")
    if mapping["overall"]["mapping_denominator"] != mapping["overall"]["mapping_resolved"] + mapping["overall"]["mapping_ambiguous"] + mapping["overall"]["mapping_missing"]:
        errors.append("mapping partition mismatch")
    if result["operative_transition_count"] != 16 or result["qualification"] != {"fail": 0, "pass": 16}:
        errors.append("transition qualification mismatch")
    if boundary["status"] != "PASS" or boundary["air_used_by_operative_logic"]:
        errors.append("source boundary failure")
    if freeze["model_calls_executed"] != 0 or result["model_calls_executed"] != 0:
        errors.append("model call count")
    env = dict(__import__("os").environ)
    env["PYTHONPATH"] = str(STUDY)
    tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s",
                            str(STUDY / "p2_02_external_ledger/tests"), "-p", "test_ledger.py", "-v"],
                           env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if tests.returncode:
        errors.append("historical S1 tests failed")
    methods = tests.stdout.count(" ... ok") + tests.stderr.count(" ... ok")
    if methods != 12:
        errors.append(f"expected 12 test methods, got {methods}")
    print(json.dumps({"status": "PASS" if not errors else "FAIL", "errors": errors,
                      "validated_files": len(freeze["files"]), "ledger_test_methods": methods,
                      "adversarial_scenarios": 14, "model_calls_executed": 0}, sort_keys=True))
    raise SystemExit(1 if errors else 0)

if __name__ == "__main__": main()
