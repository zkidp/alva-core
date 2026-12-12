#!/usr/bin/env python3
from __future__ import annotations
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
STUDY = PKG.parent

def canon(x): return (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
def sha(data): return hashlib.sha256(data).hexdigest()
def load(path): return json.loads(path.read_text(encoding="utf-8"))

def main():
    errors = []
    freeze = load(STUDY / "freeze/P2-03-EXECUTION-FREEZE-01.json")
    for row in freeze["files"]:
        path = STUDY / row["path"]
        if not path.is_file() or path.stat().st_size != row["bytes"] or sha(path.read_bytes()) != row["sha256"]:
            errors.append(f"file mismatch: {row['path']}")
    if sha(canon(freeze["files"])) != freeze["aggregate_sha256"]:
        errors.append("aggregate mismatch")
    q = load(STUDY / "P2-03-ZERO-MODEL-QUALIFICATION.json")
    config = load(STUDY / "P2-03-EXECUTION-CONFIG.json")
    schedule = load(STUDY / "P2-03-EXECUTION-SCHEDULE.json")
    surfaces = load(PKG / "tool_surfaces/surface-manifest.json")
    core_regression = load(PKG / "qualification/core-readonly-regression.json")
    if q["status"] != "PASS" or q["summary"]["fail"] != 0 or q["summary"]["pass"] != 20:
        errors.append("zero-model qualification mismatch")
    if q["provider_requests_sent"] != 0 or q["model_calls_executed"] != 0:
        errors.append("provider/model calls occurred")
    if config["budgets"] != {"output_tokens": 32768, "prior_reported_total_tokens_admission": 160000,
                             "provider_requests": 32, "tool_calls": 160, "wall_seconds": 1200}:
        errors.append("budget mismatch")
    if len(schedule["primary_slots"]) != 32 or len(schedule["secondary_slots"]) != 32 or schedule["case_concurrency"] != 1:
        errors.append("schedule mismatch")
    if len(surfaces["only_difference"]) != 4:
        errors.append("treatment surface mismatch")
    if core_regression["status"] != "PASS" or any(x["status"] != "PASS" for x in core_regression["tests"]):
        errors.append("canonical core read-only regression mismatch")
    if freeze["readiness_decision"] != "READY_FOR_P2_03_MODEL_EXECUTION":
        errors.append("readiness mismatch")
    if freeze["p2_03_model_execution"] != "NOT_STARTED_NOT_AUTHORIZED" or freeze["model_calls_executed"] != 0:
        errors.append("execution state mismatch")
    env = dict(os.environ); env["PYTHONPATH"] = str(STUDY)
    resume = subprocess.run([sys.executable, STUDY / "p2_02_resume_01/validators/validate_resume_freeze.py"],
                            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if resume.returncode:
        errors.append("P2-02 Resume 01 validation failed")
    print(json.dumps({"status": "PASS" if not errors else "FAIL", "errors": errors,
                      "validated_files": len(freeze["files"]), "qualification_checks": q["summary"],
                      "provider_requests_sent": 0, "model_calls_executed": 0}, sort_keys=True))
    raise SystemExit(1 if errors else 0)

if __name__ == "__main__": main()
