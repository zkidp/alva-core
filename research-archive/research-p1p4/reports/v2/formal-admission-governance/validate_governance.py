#!/usr/bin/env python3
"""Independent read-only validator for formal-admission governance artifacts."""

import hashlib
import json
from pathlib import Path


OUT = Path(__file__).resolve().parent


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


amendment = load("FORMAL-ADMISSION-GOVERNANCE-AMENDMENT.json")
review = load("FORMAL-ADMISSION-REVIEW.json")
validation = load("FORMAL-ADMISSION-VALIDATION.json")
logic_text = json.dumps({k: x["admission_logic"] for k, x in review["studies"].items()}, sort_keys=True).lower()
forbidden_logic_terms = ["correctness", "token", "safe", "recovery", "variance", "interval", "effect", "0.21875", "0.083333"]

checks = {
    "validation_pass": validation["status"] == "PASS",
    "post_pilot_pre_formal": amendment["timing"] == "POST_PILOT_PRE_FORMAL" and amendment["preregistered"] is False,
    "outcome_independent": amendment["scientific_outcome_dependent"] is False and amendment["pilot_scientific_performance_is_admission_bearing"] is False,
    "no_scientific_design_changes": not any(amendment[k] for k in ("changes_population", "changes_treatment", "changes_endpoint", "changes_sesoi", "changes_sample_size", "changes_formal_statistics")),
    "only_execution_validity_in_boolean_logic": not any(term in logic_text for term in forbidden_logic_terms),
    "three_independent_operative_studies": set(review["studies"]) == {"SS1-V2", "SS2-V2-R1", "SS3-V2-R1"},
    "all_A_H_pass": all(len(x["predicates"]) == 8 and all(x["predicates"].values()) for x in review["studies"].values()),
    "all_admission_pass": all(x["formal_admission"] == "PASS" for x in review["studies"].values()),
    "warnings_visible_but_separate": set(review["descriptive_pilot_warnings_non_admission_bearing"]) == set(review["studies"]),
    "formal_not_started": review["formal_model_calls"] == 0 and review["formal_execution"] == "NOT_STARTED",
}
listed = {}
for line in (OUT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    listed[name] = digest
checks["sha256sums_exact"] = all(hashlib.sha256((OUT / name).read_bytes()).hexdigest() == digest for name, digest in listed.items())
failures = [k for k, v in checks.items() if not v]
print(json.dumps({"status": "PASS" if not failures else "FAIL", "checks": checks, "failures": failures}, indent=2, sort_keys=True))
raise SystemExit(1 if failures else 0)
