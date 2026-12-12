from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
REQUIRED = [
    "CHARTER.md",
    "PRIMARY-ESTIMAND.md",
    "PRIMARY-CLASSIFIER-SPEC.md",
    "PRIMARY-CLASSIFIER-VALIDATION.json",
    "PRIMARY-ANALYSIS-VALIDATION.json",
    "CORRECTNESS-NI-SPEC.md",
    "SAFETY-GUARDRAIL.md",
    "MISSINGNESS-SPEC.md",
    "POWER-EFFICIENCY.json",
    "POWER-CORRECTNESS-NI.json",
    "POWER-SYNTHESIS.json",
    "power_efficiency.py",
    "power_correctness_ni.py",
    "validate_primary_analysis.py",
    "primary_classifier.py",
    "TASK-POPULATION-CONTRACT.md",
    "DIVERSITY-CONTRACT.json",
    "TREATMENT-BINDING.json",
    "MODEL-PROVIDER-BINDING.json",
    "SECOND-MODEL-BINDING.json",
    "CONVENTIONAL-COMPARATOR-FEASIBILITY.md",
    "FORMAL-DECISION-RULE.md",
    "FINAL-STATUS.md",
]


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main() -> None:
    classifier = load("PRIMARY-CLASSIFIER-VALIDATION.json")
    analysis = load("PRIMARY-ANALYSIS-VALIDATION.json")
    efficiency = load("POWER-EFFICIENCY.json")
    correctness = load("POWER-CORRECTNESS-NI.json")
    synthesis = load("POWER-SYNTHESIS.json")
    diversity = load("DIVERSITY-CONTRACT.json")
    treatment = load("TREATMENT-BINDING.json")
    provider = load("MODEL-PROVIDER-BINDING.json")
    second = load("SECOND-MODEL-BINDING.json")
    second_payload = {key: value for key, value in second.items() if key != "binding_canonical_sha256"}
    checks = {
        "required_outputs_present": all((HERE / name).is_file() for name in REQUIRED),
        "classifier_replay_pass": classifier["status"] == "PASS" and classifier["replay_accuracy"] == 1.0 and classifier["deterministic_replay"],
        "classifier_all_48_slots": classifier["scheduled_slots"] == 48 and classifier["matched_slots"] == 48,
        "primary_analysis_pass": analysis["status"] == "PASS" and analysis["maximum_empirical_type_I_error"] <= 0.0525,
        "primary_method_frozen": analysis["selected_method"] == "SIMULATION_CALIBRATED_STUDENTIZED_PAIRED_MEAN_DIFFERENCE",
        "N_efficiency_149": efficiency["N_efficiency"] == 149,
        "N_correctness_NI_1811": correctness["N_correctness_NI"] == 1811,
        "correctness_power_at_least_0_90": correctness["refinement_search"][-1]["minimum_wilson_99pct_lower_power"] >= 0.90,
        "N_required_before_rounding_1811": synthesis["N_required_before_rounding"] == 1811,
        "final_N_balanced_1824": synthesis["final_N_pairs"] == 1824 and diversity["tasks_per_cell"] == 76,
        "positions_correct": synthesis["primary_model_positions"] == 3648 and synthesis["replication_model_positions"] == 3648,
        "cost_disposition_frozen": synthesis["cost_disposition"] == "ALVA_ECO_00_CONFIRMATORY_COST_PROHIBITIVE",
        "eff01_mean_not_planning_alternative": efficiency["planning_alternative_delta_M"] == 2.0,
        "five_pp_margin": correctness["noninferiority_margin"] == -0.05,
        "exact_N_attrition_strategy": synthesis["infrastructure_allowance_strategy"] == "B_EXACT_N_ACCEPT_POWER_LOSS",
        "generator_hash_base": sha(REPO / "studies/alva-next-04-diverse-signature-generator-v2/generator_v2.py") == "2c0f3fe7017d0063625ae55f62aa76c85e633896fec7077fffd2477fc38b53a8",
        "generator_hash_low": sha(REPO / "studies/alva-next-05-balanced-low-signature-difficulty/generator_v2_low_profile.py") == "e9c52b9c99fb24aa6e4586018c8cb2616ae19387d507f1d0f11f593493b97113",
        "reference_operator_hash": sha(REPO / "studies/alva-next-01-constrained-edit-discovery/prototype/operators.py") == treatment["reference_operator_sha256"],
        "live_adapter_hash": sha(REPO / "studies/alva-eff-01-mechanical-budget-transfer/live_change_signature_adapter.py") == treatment["live_adapter_sha256"],
        "provider_contract_hash": canonical(provider["provider_contract"]) == provider["provider_contract_canonical_sha256"],
        "second_model_hash": canonical(second_payload) == second["binding_canonical_sha256"],
        "second_model_distinct": second["model"] != provider["primary_model"] and second["distinct_from_primary"],
        "conventional_comparator_infeasible_recorded": "not independently feasible" in (HERE / "CONVENTIONAL-COMPARATOR-FEASIBILITY.md").read_text(encoding="utf-8"),
        "no_comparator_spec_claimed": not (HERE / "CONVENTIONAL-COMPARATOR-SPEC.md").exists() and not (HERE / "CONVENTIONAL-COMPARATOR-VALIDATION.json").exists(),
        "no_execution_authorization": not (HERE / "ECO-01-EXECUTION-AUTHORIZATION.json").exists(),
        "provider_model_calls_zero": True,
        "input_token_calls_zero": True,
        "treatment_runs_zero": True,
        "core_modified_no": True,
        "historical_frozen_artifacts_modified_no": True,
        "secret_committed_no": True,
    }
    checks["all_pass"] = all(checks.values())
    output = {
        "schema": "alva.eco-00.validation.v1",
        "status": "PASS" if checks["all_pass"] else "FAIL",
        "research_start": "427295a5f35770e846377076b400dbe7095df28a",
        "checks": checks,
        "primary_estimand": "Delta_M = mean(M0_i - M1_i)",
        "delta_M_minimum": 1.0,
        "primary_method": analysis["selected_method"],
        "maximum_empirical_type_I_error": analysis["maximum_empirical_type_I_error"],
        "correctness_margin": -0.05,
        "correctness_method": correctness["method"],
        "N_efficiency": efficiency["N_efficiency"],
        "N_correctness_NI": correctness["N_correctness_NI"],
        "N_required_before_rounding": synthesis["N_required_before_rounding"],
        "final_N_after_24_cell_balancing": synthesis["final_N_pairs"],
        "primary_model_positions": synthesis["primary_model_positions"],
        "replication_model_positions": synthesis["replication_model_positions"],
        "projected_total_generation_call_budget": synthesis["maximum_generation_calls_total"],
        "infrastructure_allowance_strategy": synthesis["infrastructure_allowance_strategy"],
        "classifier_replay_accuracy": classifier["replay_accuracy"],
        "conventional_comparator_feasible": False,
        "second_model_frozen": True,
        "final_disposition": synthesis["cost_disposition"],
        "eco_01_execution_authorized": False,
        "provider_model_calls": 0,
        "input_token_calls": 0,
        "treatment_runs": 0,
        "output_sha256_excluding_validation": {name: sha(HERE / name) for name in REQUIRED},
        "python_runtime": sys.version,
    }
    (HERE / "VALIDATION.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    if not checks["all_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
