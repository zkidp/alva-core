#!/usr/bin/env python3
"""Mechanical consistency validator for the SS1 design-only package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


BASELINE = "df703000f353addf4f680482fec50829f48c34a9"
REQUIRED = (
    "README.md",
    "SS1-RESEARCH-QUESTION.md",
    "SS1-ARM-DIFFERENCE-MANIFEST.md",
    "SS1-TASK-BANK-SPEC.md",
    "SS1-ENDPOINTS-AND-ESTIMANDS.md",
    "SS1-MARGIN-UTILITY-JUSTIFICATION.md",
    "SS1-TELEMETRY-SCHEMA.md",
    "SS1-POWER-SIMULATION.py",
    "SS1-POWER-REPORT.md",
    "SS1-PREREG-DRAFT.md",
    "SS1-ADMISSION-GATES.md",
    "SS1-EXECUTION-BUDGET.md",
    "SS1-DESIGN-DECISION.md",
    "derived/SS1-POWER-CORRECTNESS.csv",
    "derived/SS1-POWER-TOKENS.csv",
    "derived/SS1-POWER-JOINT.csv",
    "derived/SS1-POWER-SUMMARY.json",
    "derived/SS1-PRIMARY-SIZE-VALIDATION.json",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def find_one(rows: list[dict[str, str]], **conditions: object) -> dict[str, str]:
    matches = [
        row
        for row in rows
        if all(row[key] == str(value) for key, value in conditions.items())
    ]
    if len(matches) != 1:
        raise ValueError(f"expected one row for {conditions}, got {len(matches)}")
    return matches[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-dir", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("SS1-DESIGN-VALIDATOR.json"))
    args = parser.parse_args()
    root = args.study_dir.resolve()
    checks: dict[str, dict[str, object]] = {}

    def record(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"pass": bool(passed), "detail": detail}

    missing = [name for name in REQUIRED if not (root / name).is_file()]
    record("required_artifacts", not missing, {"missing": missing, "required": len(REQUIRED)})

    texts = {
        name: (root / name).read_text(encoding="utf-8")
        for name in REQUIRED
        if name.endswith(".md") and (root / name).is_file()
    }
    baseline_files = [name for name, text in texts.items() if BASELINE in text]
    record("implementation_baseline_bound", len(baseline_files) >= 2, baseline_files)

    arm = texts.get("SS1-ARM-DIFFERENCE-MANIFEST.md", "")
    arm_terms = (
        "same operation registry and binary",
        "identical qualified semantic operation set",
        "same semantic atoms",
        "HOLD_SS1_ARM_INFORMATION_NON_EQUIVALENCE",
    )
    record("arm_isolation_contract", all(term in arm for term in arm_terms), arm_terms)

    endpoints = texts.get("SS1-ENDPOINTS-AND-ESTIMANDS.md", "")
    endpoint_terms = (
        "M = 0.075",
        "L(t) = log(Tokens(C,t) / Tokens(V,t))",
        "provider-normalized",
        "H0_tokens: Theta >= log(0.90)",
        "SS1_PASS",
    )
    record("endpoint_contract", all(term in endpoints for term in endpoint_terms), endpoint_terms)

    telemetry = texts.get("SS1-TELEMETRY-SCHEMA.md", "")
    telemetry_terms = (
        "input_tokens",
        "cached_input_tokens",
        "non_cached_input_tokens",
        "output_tokens",
        "reasoning_tokens",
        "provider_total_tokens",
        "reasoning_relationship",
        "repeated_input_tokens",
        "wire bytes",
    )
    record("api_telemetry_contract", all(term in telemetry for term in telemetry_terms), telemetry_terms)

    task_spec = texts.get("SS1-TASK-BANK-SPEC.md", "")
    task_terms = ("160", "120", "24", "eight strata", "Treatment-blind")
    record("task_population_contract", all(term in task_spec for term in task_terms), task_terms)

    decision = texts.get("SS1-DESIGN-DECISION.md", "")
    decision_headers = [
        line.strip()
        for line in decision.splitlines()
        if line.startswith("## ") and any(token in line for token in ("READY", "REQUIRES REVISION", "NOT JUSTIFIED"))
    ]
    record(
        "exactly_one_design_decision",
        decision_headers == ["## A. READY FOR TASK AUTHORING / CALIBRATION"],
        decision_headers,
    )

    forbidden_outputs = []
    for pattern in ("*SCHEDULE*", "*SESSION*", "*MODEL-RUN*", "SS2-*", "SS3-*"):
        forbidden_outputs.extend(str(path.relative_to(root)) for path in root.rglob(pattern))
    record("design_only_output_boundary", not forbidden_outputs, sorted(forbidden_outputs))

    summary_path = root / "derived/SS1-POWER-SUMMARY.json"
    if summary_path.is_file():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        proposed = summary.get("proposed_design", {})
        record(
            "power_design_binding",
            summary.get("simulations_per_scenario") == 5000
            and proposed.get("tasks") == 120
            and proposed.get("replicates_per_arm") == 3
            and proposed.get("formal_sessions") == 720
            and proposed.get("correctness_margin") == 0.075
            and summary.get("alpha_each_coprimary") == 0.04
            and summary.get("token_sesoi_reduction") == 0.10
            and summary.get("token_design_alternative_reduction") == 0.20,
            {"simulations": summary.get("simulations_per_scenario"), "proposed": proposed},
        )
        output_paths = {
            "correctness": root / "derived/SS1-POWER-CORRECTNESS.csv",
            "tokens": root / "derived/SS1-POWER-TOKENS.csv",
            "joint": root / "derived/SS1-POWER-JOINT.csv",
            "primary_size_validation": root / "derived/SS1-PRIMARY-SIZE-VALIDATION.json",
        }
        observed_hashes = {name: sha256(path) for name, path in output_paths.items() if path.is_file()}
        record("power_output_hashes", observed_hashes == summary.get("output_sha256"), observed_hashes)

        correctness = csv_rows(output_paths["correctness"])
        selected_power = find_one(
            correctness,
            tasks=120,
            replicates=3,
            baseline=0.7,
            margin=0.075,
            state="preservation",
            true_delta=0.0,
        )
        power_value = float(selected_power["noninferiority_rejection_rate"])
        size_validation = json.loads(
            output_paths["primary_size_validation"].read_text(encoding="utf-8")
        )
        correctness_size = size_validation["correctness_null_boundary"]
        size_value = float(correctness_size["rate"])
        size_mcse = float(correctness_size["mcse"])
        record(
            "correctness_operating_characteristics",
            power_value >= 0.80
            and size_validation["simulations"] == 50000
            and size_validation["primary_nominal_alpha"] == 0.04
            and size_value <= 0.05,
            {"power": power_value, "null_boundary_rate": size_value, "null_boundary_mcse": size_mcse},
        )

        token_rows = csv_rows(output_paths["tokens"])
        token_power = find_one(
            token_rows,
            tasks=120,
            replicates=3,
            paired_token_correlation=0.6,
            relative_token_reduction=0.2,
        )
        token_null = find_one(
            token_rows,
            tasks=120,
            replicates=3,
            paired_token_correlation=0.6,
            relative_token_reduction=0.1,
        )
        record(
            "token_operating_characteristics",
            float(token_power["token_reduction_rejection_rate"]) >= 0.90
            and float(token_null["token_reduction_rejection_rate"]) <= 0.05
            and float(size_validation["token_null_boundary"]["rate"]) <= 0.05,
            {
                "power_20_percent": token_power,
                "sesoi_boundary": token_null,
                "size_validation": size_validation["token_null_boundary"],
            },
        )

        joint = csv_rows(output_paths["joint"])
        selected_joint = [
            float(row["joint_power"])
            for row in joint
            if row["tasks"] == "120"
            and row["replicates"] == "3"
            and row["relative_token_reduction"] == "0.2"
        ]
        record(
            "joint_power_sensitivity",
            len(selected_joint) == 3 and min(selected_joint) >= 0.80,
            {"values": selected_joint, "minimum": min(selected_joint) if selected_joint else None},
        )

    passed = all(item["pass"] for item in checks.values())
    artifact_hashes = {
        name: sha256(root / name)
        for name in REQUIRED
        if (root / name).is_file()
    }
    result = {
        "schema_version": "ss1-design-validator-v1",
        "study": "SS1_AGENT_IO_ECONOMY",
        "mode": "DESIGN_ONLY",
        "checks": checks,
        "summary": {"passed": sum(item["pass"] for item in checks.values()), "total": len(checks)},
        "artifact_sha256": artifact_hashes,
        "status": "PASS" if passed else "HOLD",
        "authorized_next_stage": "TASK_AUTHORING_AND_BLINDED_CALIBRATION" if passed else "NONE",
        "formal_model_execution": "NOT_AUTHORIZED",
        "ss2_design": "NOT_STARTED",
    }
    output = args.output if args.output.is_absolute() else root / args.output
    # Keep the committed validator record byte-identical across Windows/Linux.
    output.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf-8"))
    print(json.dumps({"status": result["status"], "checks": result["summary"], "output": str(output)}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
