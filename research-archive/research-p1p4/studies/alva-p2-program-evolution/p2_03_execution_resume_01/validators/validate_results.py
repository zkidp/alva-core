#!/usr/bin/env python3
"""Validate the public P2-03 resumed-execution result freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


root = Path(__file__).resolve().parents[1]
freeze = json.loads((root / "freeze/P2-03-EXECUTION-RESUME-01-FREEZE.json").read_text(encoding="utf-8"))
errors = []
for record in freeze["records"]:
    path = root / record["path"]
    if not path.is_file():
        errors.append(f"missing:{record['path']}")
        continue
    data = path.read_bytes()
    if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
        errors.append(f"hash:{record['path']}")
if hashlib.sha256(canonical(freeze["records"])).hexdigest() != freeze["aggregate_sha256"]:
    errors.append("aggregate")

primary = json.loads((root / "results/P2-03-PRIMARY-CHAINS.json").read_text(encoding="utf-8"))
step = json.loads((root / "results/P2-03-STEP-LOCAL.json").read_text(encoding="utf-8"))
accounting = json.loads((root / "results/P2-03-ACCOUNTING.json").read_text(encoding="utf-8"))
validation = json.loads((root / "results/P2-03-VALIDATION.json").read_text(encoding="utf-8"))
if len(primary["chains"]) != 4 or any(c["correct_prefix_length"] != 0 for c in primary["chains"]): errors.append("primary")
if primary["schedule"] != {"executed":4,"not_run_chain_stop":28,"slot_1_original_provider_attempts_retained":5,"slot_1_rerun":False,"total_primary_slots":32}: errors.append("primary_schedule")
if len(step["sessions"]) != 32 or step["counts"]["S0"]["sessions"] != 16 or step["counts"]["S1"]["sessions"] != 16: errors.append("secondary")
if step["counts"]["S0"]["pass"] != 6 or step["counts"]["S1"]["pass"] != 7: errors.append("secondary_counts")
if accounting["model_calls_during_amendment"] != 0 or accounting["scientific_operative_model_attempts"]["retries"] != 0: errors.append("accounting")
if validation["status"] != "PASS" or validation["p2_04_started"]: errors.append("validation")
print(json.dumps({"status": "PASS" if not errors else "FAIL", "errors": errors, "hash_bound_artifacts": len(freeze["records"]), "model_calls": 0}, sort_keys=True))
raise SystemExit(bool(errors))
