#!/usr/bin/env python3
"""Build the deterministic public manifest for P2-03 Incident 01."""
import hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREEZE = HERE / "freeze/P2-03-INCIDENT-01-FREEZE.json"

def canon(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")

def sha(data):
    return hashlib.sha256(data).hexdigest()

paths = [p for p in sorted(HERE.rglob("*")) if p.is_file() and
         p != FREEZE and "__pycache__" not in p.parts and p.suffix != ".pyc"]
files = [{"bytes": p.stat().st_size, "path": p.relative_to(HERE).as_posix(),
          "sha256": sha(p.read_bytes())} for p in paths]
row = {
    "core_binary_sha256": "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba",
    "core_changed": False,
    "core_commit": "ed52e4483921c4a21e19f0a7a0145ed32e6be56f",
    "execution_freeze_aggregate_sha256": "0709de0853a79e068f76b5451ce5d7401613f3f004375198fda37bae10eedf58",
    "execution_freeze_head": "dca0b9defb09cbd5aba4616a3fcc32bb76736f47",
    "files": files,
    "incident_id": "P2-03-INCIDENT-01",
    "model_calls_executed": 5,
    "p2_03_outcome": "NOT_ESTIMABLE_UNDER_INCIDENT",
    "private_archive_sha256": "02cc15cb97ebb1177659ade19db475121b70f7bf435edb160bccfb410c5d7e01",
    "schema": "alva-p2-03-incident-01-freeze-v1",
    "status": "FROZEN_INCIDENT_STOP",
}
row["aggregate_sha256"] = sha(canon(files))
FREEZE.parent.mkdir(parents=True, exist_ok=True)
FREEZE.write_bytes(canon(row))
print(json.dumps({"aggregate_sha256": row["aggregate_sha256"],
                  "files": len(files), "status": row["status"]}, sort_keys=True))

