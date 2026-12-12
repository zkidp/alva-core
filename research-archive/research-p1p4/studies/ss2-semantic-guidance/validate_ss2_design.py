#!/usr/bin/env python3
"""Mechanical consistency validator for the SS2 design-only package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


REQUIRED = [
    "SS2-RESEARCH-QUESTIONS.md",
    "SS2-DESIGN-ALTERNATIVES.md",
    "SS2-INFORMATION-EQUIVALENCE-CONTRACT.md",
    "SS2-DIAGNOSTIC-ATOM-SCHEMA.json",
    "SS2-REPAIR-CLOSURE-SPEC.md",
    "SS2-TREATMENT-FIDELITY-ADMISSION.md",
    "SS2-SESOI-UTILITY-JUSTIFICATION.md",
    "SS2-REVIEWER-AMENDMENT-01.md",
    "SS2-TASK-BANK-SPEC.md",
    "SS2-ENDPOINTS-AND-ESTIMANDS.md",
    "SS2-MECHANISM-MEASURES.md",
    "SS2-POWER-SIMULATION.py",
    "SS2-POWER-REPORT.md",
    "SS2-PREREG-DRAFT.md",
    "SS2-ADMISSION-GATES.md",
    "SS2-EXECUTION-BUDGET.md",
    "SS2-DESIGN-DECISION.md",
    "derived/SS2-POWER-GRID.csv",
    "derived/SS2-PRIMARY-SIZE-VALIDATION.json",
    "derived/SS2-POWER-SUMMARY.json",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-dir", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("SS2-DESIGN-VALIDATOR.json"))
    args = parser.parse_args()
    root = args.study_dir.resolve()
    checks = {}

    def record(name: str, passed: bool, detail) -> None:
        checks[name] = {"pass": bool(passed), "detail": detail}

    missing = [item for item in REQUIRED if not (root / item).is_file()]
    record("required_artifacts", not missing, {"missing": missing})

    rq = (root / "SS2-RESEARCH-QUESTIONS.md").read_text(encoding="utf-8")
    alternatives = (root / "SS2-DESIGN-ALTERNATIVES.md").read_text(encoding="utf-8")
    contract = (root / "SS2-INFORMATION-EQUIVALENCE-CONTRACT.md").read_text(encoding="utf-8")
    endpoints = (root / "SS2-ENDPOINTS-AND-ESTIMANDS.md").read_text(encoding="utf-8")
    prereg = (root / "SS2-PREREG-DRAFT.md").read_text(encoding="utf-8")
    budget = (root / "SS2-EXECUTION-BUDGET.md").read_text(encoding="utf-8")
    decision = (root / "SS2-DESIGN-DECISION.md").read_text(encoding="utf-8")
    fidelity = (root / "SS2-TREATMENT-FIDELITY-ADMISSION.md").read_text(encoding="utf-8")
    task_bank = (root / "SS2-TASK-BANK-SPEC.md").read_text(encoding="utf-8")
    fidelity_flat = " ".join(fidelity.split())
    task_bank_flat = " ".join(task_bank.split())

    record("hypotheses_separated", "H-A" in rq and "H-B" in rq, None)
    record("three_arm_paired_selected", "three-arm paired" in alternatives.lower(), None)
    record("same_text_mutation", "transactional text" in alternatives.lower(), None)
    record("information_equivalence", "multiset equality" in contract, None)
    record(
        "treatment_fidelity",
        "Mechanical Impact Oracle" in fidelity
        and "Task Correctness Oracle" in fidelity
        and "recall = 1.0" in fidelity
        and "precision >= 0.75" in fidelity
        and "false positives <= 2" in fidelity,
        None,
    )
    record(
        "generator_input_closure",
        "may not read the Author-A hidden task structure" in fidelity_flat
        and "File and API access is deny-by-default" in fidelity_flat,
        None,
    )
    record(
        "membership_before_pilot",
        "before any pilot model call" in task_bank_flat
        and "cannot influence formal membership" in task_bank_flat,
        None,
    )
    record("one_primary_contrast", "H0: Delta_R <= 0.05" in endpoints, None)
    record("formal_population", "96 fresh tasks" in prereg and "three independent sessions" in prereg, None)
    record("model_execution_closed", "NOT_AUTHORIZED" in prereg, None)
    record("absolute_ceiling", "1008" in budget and "before call 1009" in budget, None)
    record("decision_exact", "## A. READY FOR TASK AUTHORING / CALIBRATION" in decision, None)

    schema = json.loads((root / "SS2-DIAGNOSTIC-ATOM-SCHEMA.json").read_text(encoding="utf-8"))
    record("closed_atom_schema", schema.get("additionalProperties") is False, None)
    summary = json.loads((root / "derived/SS2-POWER-SUMMARY.json").read_text(encoding="utf-8"))
    size = json.loads((root / "derived/SS2-PRIMARY-SIZE-VALIDATION.json").read_text(encoding="utf-8"))
    record(
        "power_binding",
        summary["proposed_design"] == {
            "design": "THREE_ARM_PAIRED", "tasks": 96,
            "replicates_per_arm": 3, "formal_sessions": 864,
        } and summary["minimum_worthwhile_gain"] == 0.05 and summary["design_effect"] == 0.15,
        summary["proposed_design"],
    )
    rows = list(csv.DictReader((root / "derived/SS2-POWER-GRID.csv").open(encoding="utf-8", newline="")))
    selected = [r for r in rows if r["tasks"] == "96" and r["replicates"] == "3" and r["structured_baseline"] == "0.65" and r["task_correlation"] == "0.55" and r["repair_closure_gain"] == "0.15"]
    record("selected_power", len(selected) == 1 and float(selected[0]["rejection_rate"]) >= 0.90, selected)
    record("primary_size", size["simulations"] == 50000 and size["rejection_rate"] <= 0.06 and size["status"] == "PASS", size)

    passed = all(item["pass"] for item in checks.values())
    result = {
        "schema_version": "ss2-design-validator-v1",
        "mode": "DESIGN_ONLY",
        "checks": checks,
        "summary": {"passed": sum(v["pass"] for v in checks.values()), "total": len(checks)},
        "artifact_sha256": {item: sha(root / item) for item in REQUIRED if (root / item).is_file()},
        "status": "PASS" if passed else "HOLD",
        "formal_model_execution": "NOT_AUTHORIZED",
        "ss1_outcomes_used": False,
        "ss3_design": "NOT_STARTED"
    }
    output = args.output if args.output.is_absolute() else root / args.output
    output.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf-8"))
    print(json.dumps({"status": result["status"], "summary": result["summary"]}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
