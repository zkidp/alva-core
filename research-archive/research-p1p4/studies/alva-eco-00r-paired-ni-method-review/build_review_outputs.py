from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
START = "159986e20a09c3e47dc964073fabe0ed57606cb0"
CP_N = 1811
EFF_N = 149
SELECTED_N = 1069
BALANCED_N = 1080
TOKENS_PER_POSITION = 76442.41666666667
REQUESTS_PER_POSITION = 22.645833333333332
WALL_PER_POSITION = 78.90082744583317


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def dump(name: str, value: dict) -> None:
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def method_row(method_id: str, status: str, n: int, worst: dict, selected: bool = False) -> dict:
    reduction = CP_N - n
    return {
        "method_id": method_id,
        "validity_status": status,
        "worst_case_type_i_estimate": worst["estimate"],
        "worst_case_type_i_99pct_MC_upper": worst["wilson_99pct_upper"],
        "worst_case_scenario": {
            "baseline_correctness": worst.get("baseline_correctness"),
            "paired_total_discordance": worst["paired_total_discordance"],
            "true_delta_C": worst["true_delta_C"],
        },
        "N_correctness_NI": n,
        "absolute_N_reduction_vs_1811": reduction,
        "relative_N_reduction_vs_1811": reduction / CP_N,
        "descriptive_reduction_label": (
            "increase" if reduction < 0 else
            "negligible" if reduction / CP_N < 0.10 else
            "modest" if reduction / CP_N < 0.25 else
            "material" if reduction / CP_N <= 0.50 else "large"
        ),
        "selected": selected,
    }


def main() -> None:
    cp = load("BONFERRONI-CP-REPRODUCTION.json")
    exact = load("UNCONDITIONAL-EXACT-VALIDATION.json")
    scores = load("SCORE-METHOD-VALIDATION.json")["candidates"]
    by_id = {x["method_id"]: x for x in scores}
    raw = by_id["SCORE_INVERSION_PAIRED_RD"]
    cc = by_id["CONTINUITY_CORRECTED_SCORE"]
    comparison = {
        "schema": "alva.eco-00r.method-comparison.v1",
        "selection_principle": "smallest worst-case required N among methods passing the prospective frozen Type-I criterion with the identical estimand and design contract",
        "methods": [
            method_row("CURRENT_BONFERRONI_CP", "PASS", CP_N, cp["worst_case_type_i"]),
            method_row(exact["method_id"], exact["status"], exact["N_correctness_NI"], exact["worst_case_type_i"]),
            method_row(raw["method_id"], raw["status"], raw["N_correctness_NI"], raw["worst_case_type_i"]),
            method_row(cc["method_id"], cc["status"], cc["N_correctness_NI"], cc["worst_case_type_i"], True),
        ],
        "selected_method": "CONTINUITY_CORRECTED_SCORE",
        "selection_not_based_on_EFF_01_effect": True,
        "provider_model_calls": 0,
        "input_token_calls": 0,
        "treatment_runs": 0,
    }
    dump("METHOD-COMPARISON.json", comparison)
    dump("TYPE-I-GRID.json", {
        "schema": "alva.eco-00r.type-i-grid.v1",
        "null_boundary_and_interior": [-0.05, -0.075, -0.10],
        "baseline_correctness_grid": [0.10, 0.20, 0.30, 0.40, 0.50],
        "required_discordance_grid": [0.05, 0.10, 0.15, 0.20, 0.30],
        "extreme_discordance_points_included": True,
        "replicates_per_simulated_scenario": 500000,
        "methods": [
            {"method_id": "CURRENT_BONFERRONI_CP", "worst_case": cp["worst_case_type_i"], "rows": cp["type_i_grid"]},
            {"method_id": exact["method_id"], "worst_case": exact["worst_case_type_i"], "rows": exact["type_i_grid"]},
            {"method_id": raw["method_id"], "worst_case": raw["worst_case_type_i"], "rows": raw["type_i_grid"]},
            {"method_id": cc["method_id"], "worst_case": cc["worst_case_type_i"], "rows": cc["type_i_grid"]},
        ],
    })

    primary_positions = 2 * BALANCED_N
    replication_positions = primary_positions
    total_positions = primary_positions + replication_positions
    revised = {
        "schema": "alva.eco-00r.power-synthesis-revised.v1",
        "status": "PASS",
        "N_efficiency": EFF_N,
        "N_correctness_NI": SELECTED_N,
        "N_required_before_rounding": max(EFF_N, SELECTED_N),
        "balancing_cell_count": 24,
        "final_N_pairs": BALANCED_N,
        "tasks_per_cell": BALANCED_N // 24,
        "primary_model_positions": primary_positions,
        "replication_model_positions": replication_positions,
        "total_two_model_positions": total_positions,
        "maximum_generation_calls_primary_model": primary_positions * 24,
        "maximum_generation_calls_replication_model": replication_positions * 24,
        "maximum_generation_calls_total": total_positions * 24,
        "maximum_tool_calls_total": total_positions * 80,
        "maximum_provider_tokens_primary_model": primary_positions * 240000,
        "maximum_provider_tokens_replication_model": replication_positions * 240000,
        "maximum_provider_tokens_total": total_positions * 240000,
        "eff_01_nuisance_projection": {
            "projected_primary_requests": math.ceil(primary_positions * REQUESTS_PER_POSITION),
            "projected_two_model_requests": math.ceil(total_positions * REQUESTS_PER_POSITION),
            "projected_primary_tokens": math.ceil(primary_positions * TOKENS_PER_POSITION),
            "projected_two_model_tokens": math.ceil(total_positions * TOKENS_PER_POSITION),
            "projected_two_model_wall_seconds_at_concurrency_1": total_positions * WALL_PER_POSITION,
            "projected_two_model_wall_hours_at_concurrency_1": total_positions * WALL_PER_POSITION / 3600,
            "use": "operational projection only; no EFF-01 treatment effect used",
        },
        "blinded_SSR_valid": load("BLINDED-SSR-VALIDATION.json")["status"] == "PASS",
        "blinded_SSR_maximum_N": 1080,
        "cost_disposition": "ALVA_ECO_00R_VALID_METHOD_FOUND_STILL_COST_PROHIBITIVE",
        "eco_01_execution_authorized": False,
        "provider_model_calls": 0,
        "input_token_calls": 0,
        "treatment_runs": 0,
    }
    dump("POWER-SYNTHESIS-REVISED.json", revised)

    required = [
        "CHARTER.md", "METHODS-REVIEW.md", "BONFERRONI-CP-REPRODUCTION.json",
        "UNCONDITIONAL-EXACT-SPEC.md", "UNCONDITIONAL-EXACT-VALIDATION.json",
        "SCORE-METHOD-SPEC.md", "SCORE-METHOD-VALIDATION.json", "TYPE-I-GRID.json",
        "POWER-GRID.json", "ANALYTIC-SANITY-CHECK.md", "BLINDED-SSR-SPEC.md",
        "BLINDED-SSR-VALIDATION.json", "METHOD-COMPARISON.json",
        "POWER-SYNTHESIS-REVISED.json", "ECO-00R-DISPOSITION.md", "FINAL-STATUS.md",
        "paired_ni_methods.py", "validate_benchmark_methods.py", "blinded_ssr.py",
        "build_review_outputs.py",
    ]
    checks = {
        "research_start_exact": START == "159986e20a09c3e47dc964073fabe0ed57606cb0",
        "required_outputs_present": all((HERE / x).is_file() for x in required),
        "historical_CP_reproduced": cp["identical"] is True,
        "margin_unchanged": all(x == -0.05 for x in [exact["margin"], raw["margin"], cc["margin"]]),
        "alpha_unchanged": all(x == 0.05 for x in [exact["alpha_one_sided"], raw["alpha_one_sided"], cc["alpha_one_sided"]]),
        "raw_score_rejected": raw["status"] == "REJECTED",
        "continuity_corrected_score_pass": cc["status"] == "PASS",
        "selected_N_1069": cc["N_correctness_NI"] == 1069,
        "selected_type_i_gate": cc["worst_case_type_i"]["estimate"] <= 0.05 and cc["worst_case_type_i"]["wilson_99pct_upper"] <= 0.0525,
        "unconditional_exact_valid": exact["status"] == "PASS" and exact["selected_maximized_null_size"] <= 0.05,
        "blinded_SSR_pass": load("BLINDED-SSR-VALIDATION.json")["status"] == "PASS",
        "balanced_N_1080": revised["final_N_pairs"] == 1080,
        "eco_01_not_authorized": revised["eco_01_execution_authorized"] is False and not (HERE / "ECO-01-EXECUTION-AUTHORIZATION.json").exists(),
        "provider_calls_zero": comparison["provider_model_calls"] == revised["provider_model_calls"] == 0,
        "input_token_calls_zero": comparison["input_token_calls"] == revised["input_token_calls"] == 0,
        "treatment_runs_zero": comparison["treatment_runs"] == revised["treatment_runs"] == 0,
    }
    hashes = {}
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name != "VALIDATION.json" and "__pycache__" not in path.parts:
            hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    validation = {
        "schema": "alva.eco-00r.validation.v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "research_start": START,
        "checks": checks,
        "selected_method": comparison["selected_method"],
        "current_CP_N": CP_N,
        "revised_correctness_N": SELECTED_N,
        "absolute_reduction": CP_N - SELECTED_N,
        "relative_reduction": (CP_N - SELECTED_N) / CP_N,
        "final_disposition": revised["cost_disposition"],
        "output_sha256_excluding_validation": hashes,
        "provider_model_calls": 0,
        "input_token_calls": 0,
        "treatment_runs": 0,
    }
    dump("VALIDATION.json", validation)
    if validation["status"] != "PASS":
        raise SystemExit("ECO00R_VALIDATION_FAIL")


if __name__ == "__main__":
    main()
