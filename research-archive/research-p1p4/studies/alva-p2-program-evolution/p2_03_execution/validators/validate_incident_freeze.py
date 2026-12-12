#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
FREEZE = HERE / "freeze/P2-03-INCIDENT-01-FREEZE.json"
canon = lambda x: (json.dumps(x, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":")) + "\n").encode("utf-8")
sha = lambda b: hashlib.sha256(b).hexdigest()
row = json.loads(FREEZE.read_text(encoding="utf-8"))
errors = []
for record in row["files"]:
    path = HERE / record["path"]
    if not path.is_file() or path.stat().st_size != record["bytes"] or sha(path.read_bytes()) != record["sha256"]:
        errors.append(record["path"])
if sha(canon(row["files"])) != row["aggregate_sha256"]:
    errors.append("aggregate_sha256")
if row["model_calls_executed"] != 5 or row["status"] != "FROZEN_INCIDENT_STOP":
    errors.append("status_or_accounting")
print(json.dumps({"errors": errors, "status": "PASS" if not errors else "FAIL",
                  "validated_files": len(row["files"])}, sort_keys=True))
sys.exit(1 if errors else 0)
