#!/usr/bin/env python3
"""Independent read-only replay validator for the ALVA V2 pilot closure."""

import hashlib
import json
from collections import Counter
from pathlib import Path


OUT = Path(__file__).resolve().parent
REPO = OUT.parents[2]
PILOT = REPO / "studies/alva-substrate-studies-v2/pilot-luna-v2"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


rows = [json.loads(x) for x in (PILOT / "results/V2-PILOT-SESSION-RESULTS.jsonl").open(encoding="utf-8")]
schedule = load(PILOT / "freeze/V2-PILOT-SCHEDULE.json")["rows"]
ss1 = load(OUT / "SS1-PILOT-CLOSURE.json")
ss2 = load(OUT / "SS2-R1-PILOT-CLOSURE.json")
ss3 = load(OUT / "SS3-R1-PILOT-CLOSURE.json")
decisions = load(OUT / "FORMAL-ADMISSION-DECISIONS.json")
validation = load(OUT / "PILOT-CLOSURE-VALIDATION.json")

identity = lambda r: (r["session_id"], r["execution_ordinal"], r["candidate_id"], r["arm"], r["replicate"], r["interleaving"], r["agent_role"])
checks = {
    "closure_validation_pass": validation["status"] == "PASS",
    "session_schedule_identity_exact": {identity(r) for r in rows} == {identity(r) for r in schedule},
    "session_counts_exact": Counter(r["study"] for r in rows) == {"SS1-V2": 64, "SS2-V2": 96, "SS3-V2": 96},
    "ss1_outcomes_replay": {a: sum(r["outcome"] for r in rows if r["study"] == "SS1-V2" and r["arm"] == a) for a in ("V", "C")} == {"V": 24, "C": 24},
    "ss2_outcomes_replay": {a: sum(r["outcome"] for r in rows if r["study"] == "SS2-V2" and r["arm"] == a) for a in ("P", "S", "R")} == {"P": 32, "S": 32, "R": 25},
    "ss3_outcomes_replay": {a: sum(r["outcome"] for r in rows if r["study"] == "SS3-V2" and r["arm"] == a) for a in ("G", "A")} == {"G": 38, "A": 34},
    "reported_arm_counts_exact": ss1["arms"]["V"]["successes"] == 24 and ss1["arms"]["C"]["successes"] == 24 and ss2["arms"]["R"]["successes"] == 25 and ss3["arms_session_level"]["A"]["successes"] == 34,
    "all_study_decisions_rule_hold": all(x["formal_admission"] == "HOLD_RULE_UNRESOLVED" for x in decisions["studies"].values()),
    "no_formal_authorization": decisions["formal_execution_authorized"] is False,
    "closure_model_calls_zero": decisions["model_calls_during_closure"] == 0,
}

listed = {}
for line in (OUT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    listed[name] = digest
checks["sha256sums_exact"] = all(hashlib.sha256((OUT / name).read_bytes()).hexdigest() == digest for name, digest in listed.items())

failures = [name for name, passed in checks.items() if not passed]
print(json.dumps({"status": "PASS" if not failures else "FAIL", "checks": checks, "failures": failures}, indent=2, sort_keys=True))
raise SystemExit(1 if failures else 0)
