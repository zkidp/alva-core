#!/usr/bin/env python3
"""Validate P2-03R's additive zero-model audit freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


root = Path(__file__).resolve().parents[1]
frozen = json.loads((root / "freeze/P2-03R-FREEZE.json").read_text(encoding="utf-8"))
errors = []
for record in frozen["records"]:
    path = root / record["path"]
    if not path.is_file():
        errors.append("missing:" + record["path"])
        continue
    data = path.read_bytes()
    if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
        errors.append("hash:" + record["path"])
if hashlib.sha256(canonical(frozen["records"])).hexdigest() != frozen["aggregate_sha256"]:
    errors.append("aggregate")

requirements = json.loads((root / "results/P2-03R-TRANSITION-REQUIREMENTS.json").read_text(encoding="utf-8"))
witnesses = json.loads((root / "results/P2-03R-WITNESS-RESULTS.json").read_text(encoding="utf-8"))
trajectory = json.loads((root / "results/P2-03R-E01-TRAJECTORY-DIAGNOSTIC.json").read_text(encoding="utf-8"))
correlation = json.loads((root / "results/P2-03R-OUTCOME-CORRELATION.json").read_text(encoding="utf-8"))
decision = json.loads((root / "results/P2-03R-DECISION.json").read_text(encoding="utf-8"))
validation = json.loads((root / "results/P2-03R-VALIDATION.json").read_text(encoding="utf-8"))
if len(requirements["transitions"]) != 16 or requirements["summary"]["introduction_steps"] != 4: errors.append("requirements")
if witnesses["summary"] != {"hold_audit_implementation_defect":0,"reachable":16,"unreachable_tool_surface":0}: errors.append("witnesses")
if len(trajectory["sessions"]) != 8 or trajectory["hidden_reasoning_exposed"]: errors.append("trajectory")
if sum(correlation["counts"].values()) != 16 or any(key.startswith("unreachable") for key in correlation["counts"]): errors.append("correlation")
if decision["decision"] != "ACTION_SPACE_COMPLETE" or decision["option"] != "A": errors.append("decision")
if validation["status"] != "PASS" or validation["model_calls_executed"] != 0 or validation["provider_requests"] != 0 or validation["p2_04_started"]: errors.append("validation")
print(json.dumps({"status": "PASS" if not errors else "FAIL", "errors": errors,
    "hash_bound_files": len(frozen["records"]), "reachable": witnesses["summary"]["reachable"],
    "model_calls": 0, "provider_requests": 0}, sort_keys=True))
raise SystemExit(bool(errors))
