#!/usr/bin/env python3
"""Layer-1 deterministic mechanism extraction for CONFIRMATORY-01 (64 runs)."""
import json, os, sys
sys.path.insert(0, "/home/ubuntu/confirmatory")
from extract_rfc0006_mechanism import extract

EXEC = "/home/ubuntu/replay/confirmatory/execution"
OUT = "/home/ubuntu/replay/confirmatory/MECHANISM-CONFIRMATORY-01.json"

runlog = json.load(open(os.path.join(EXEC, "RUNLOG.json")))
out = {}
for r in runlog:
    rd = os.path.join(EXEC, r["task"], r["arm"].lower(), "run-%02d" % r["rep"])
    sess = os.path.join(rd, "session.jsonl")
    feats = extract(sess)
    if feats is None:
        print("skip", r["run_id"], "no session")
        continue
    feats["meta"] = {
        "run_id": r["run_id"], "task": r["task"], "arm": r["arm"],
        "rep": r["rep"], "hidden_verifier": r.get("hidden_verifier"),
        "build_ok": r.get("build_ok"), "avcr": 1 if (r.get("hidden_verifier") is True
                                                     and r.get("build_ok") is True) else 0,
        "wall_clock_s": r.get("wall_clock_s"), "timeout": r.get("timeout"),
        "agent_exit": str(r.get("agent_exit")),
    }
    out[r["run_id"]] = feats
json.dump(out, open(OUT, "w"), indent=1)
print("extracted", len(out), "runs ->", OUT)
