#!/usr/bin/env python3
"""Deterministic, model-free power simulation for SS1.

The simulation is a design sensitivity analysis, not observed ALVA evidence.
It uses task-paired Gaussian-copula Bernoulli outcomes for correctness and
paired lognormal API-token totals. Formal analysis remains at task grain.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats


SEED = 2026090501
TASK_COUNTS = (48, 60, 72, 96, 104, 120)
REPLICATES = (1, 2, 3)
BASELINES = (0.60, 0.70, 0.80)
MARGINS = (0.05, 0.075, 0.10)
TOKEN_CORRELATIONS = (0.30, 0.60, 0.80)
TOKEN_REDUCTIONS = (0.00, 0.10, 0.15, 0.20, 0.25, 0.30)
OUTCOME_LOADINGS = (-0.30, 0.00, 0.30)
PRIMARY_ALPHA = 0.04
TOKEN_SESOI_REDUCTION = 0.10
TOKEN_DESIGN_ALTERNATIVE_REDUCTION = 0.20
NULL_VALIDATION_SIMULATIONS = 50_000
CORRECTNESS_TASK_CORRELATION = 0.55
TOKEN_LOG_SD = 0.45
TOKEN_BASELINE_MEAN = 50_000.0


def paired_t_reject_greater(values: np.ndarray, null: float) -> np.ndarray:
    n = values.shape[1]
    mean = values.mean(axis=1)
    sd = values.std(axis=1, ddof=1)
    se = sd / math.sqrt(n)
    critical = stats.t.ppf(1.0 - PRIMARY_ALPHA, n - 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        statistic = (mean - null) / se
    statistic = np.where(se == 0, np.where(mean > null, np.inf, -np.inf), statistic)
    return statistic > critical


def paired_t_reject_less(values: np.ndarray, null: float = 0.0) -> np.ndarray:
    n = values.shape[1]
    mean = values.mean(axis=1)
    sd = values.std(axis=1, ddof=1)
    se = sd / math.sqrt(n)
    critical = stats.t.ppf(PRIMARY_ALPHA, n - 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        statistic = (mean - null) / se
    statistic = np.where(se == 0, np.where(mean < null, -np.inf, np.inf), statistic)
    return statistic < critical


def correctness_decisions(
    rng: np.random.Generator,
    studies: int,
    tasks: int,
    replicates: int,
    p_verbose: float,
    p_compact: float,
) -> tuple[np.ndarray, np.ndarray]:
    threshold_v = stats.norm.ppf(p_verbose)
    threshold_c = stats.norm.ppf(p_compact)
    common = rng.standard_normal((studies, tasks, 1))
    scale_common = math.sqrt(CORRECTNESS_TASK_CORRELATION)
    scale_residual = math.sqrt(1.0 - CORRECTNESS_TASK_CORRELATION)
    z_v = scale_common * common + scale_residual * rng.standard_normal(
        (studies, tasks, replicates)
    )
    z_c = scale_common * common + scale_residual * rng.standard_normal(
        (studies, tasks, replicates)
    )
    score_v = (z_v <= threshold_v).mean(axis=2)
    score_c = (z_c <= threshold_c).mean(axis=2)
    differences = score_c - score_v
    return differences, common[:, :, 0]


def token_log_ratios(
    rng: np.random.Generator,
    studies: int,
    tasks: int,
    replicates: int,
    correlation: float,
    reduction: float,
    shared_difficulty: np.ndarray | None = None,
    outcome_loading: float = 0.0,
) -> np.ndarray:
    if shared_difficulty is None:
        task_factor = rng.standard_normal((studies, tasks))
    else:
        independent = rng.standard_normal((studies, tasks))
        task_factor = (
            outcome_loading * shared_difficulty
            + math.sqrt(1.0 - outcome_loading**2) * independent
        )
    task_factor = task_factor[:, :, None]
    shared_rep = rng.standard_normal((studies, tasks, replicates))
    arm_v = rng.standard_normal((studies, tasks, replicates))
    arm_c = rng.standard_normal((studies, tasks, replicates))
    task_weight = 0.35
    paired_weight = math.sqrt(max(0.0, correlation - task_weight**2))
    residual_weight = math.sqrt(max(0.0, 1.0 - task_weight**2 - paired_weight**2))
    latent_v = task_weight * task_factor + paired_weight * shared_rep + residual_weight * arm_v
    latent_c = task_weight * task_factor + paired_weight * shared_rep + residual_weight * arm_c
    center = math.log(TOKEN_BASELINE_MEAN) - 0.5 * TOKEN_LOG_SD**2
    tokens_v = np.exp(center + TOKEN_LOG_SD * latent_v).sum(axis=2)
    tokens_c = np.exp(center + math.log(1.0 - reduction) + TOKEN_LOG_SD * latent_c).sum(axis=2)
    return np.log(tokens_c / tokens_v)


def rate_and_mcse(decisions: np.ndarray) -> tuple[float, float]:
    rate = float(decisions.mean())
    mcse = math.sqrt(rate * (1.0 - rate) / decisions.size)
    return rate, mcse


def selected_null_validation() -> dict:
    """Higher-precision selected-design size check, batched for bounded memory."""
    rng = np.random.default_rng(SEED + 1)
    batch = 1_000
    correctness_rejects = 0
    token_rejects = 0
    completed = 0
    while completed < NULL_VALIDATION_SIMULATIONS:
        current = min(batch, NULL_VALIDATION_SIMULATIONS - completed)
        differences, _ = correctness_decisions(
            rng, current, 120, 3, 0.70, 0.70 - 0.075
        )
        correctness_rejects += int(
            paired_t_reject_greater(differences, -0.075).sum()
        )
        log_ratios = token_log_ratios(
            rng, current, 120, 3, 0.60, TOKEN_SESOI_REDUCTION
        )
        token_rejects += int(
            paired_t_reject_less(
                log_ratios, math.log(1.0 - TOKEN_SESOI_REDUCTION)
            ).sum()
        )
        completed += current

    correctness_rate = correctness_rejects / completed
    token_rate = token_rejects / completed
    return {
        "schema_version": "ss1-primary-size-validation-v1",
        "seed": SEED + 1,
        "simulations": completed,
        "primary_nominal_alpha": PRIMARY_ALPHA,
        "acceptance_cap": 0.05,
        "selected_design": {
            "tasks": 120,
            "replicates": 3,
            "correctness_baseline": 0.70,
            "correctness_margin": 0.075,
            "paired_token_correlation": 0.60,
            "token_sesoi_reduction": TOKEN_SESOI_REDUCTION,
        },
        "correctness_null_boundary": {
            "rejections": correctness_rejects,
            "rate": correctness_rate,
            "mcse": math.sqrt(correctness_rate * (1 - correctness_rate) / completed),
        },
        "token_null_boundary": {
            "rejections": token_rejects,
            "rate": token_rate,
            "mcse": math.sqrt(token_rate * (1 - token_rate) / completed),
        },
        "status": "PASS"
        if correctness_rate <= 0.05 and token_rate <= 0.05
        else "HOLD",
    }


def simulate(simulations: int) -> tuple[list[dict], list[dict], list[dict]]:
    rng = np.random.default_rng(SEED)
    correctness_rows: list[dict] = []
    token_rows: list[dict] = []
    joint_rows: list[dict] = []

    for tasks in TASK_COUNTS:
        for reps in REPLICATES:
            for baseline in BASELINES:
                for margin in MARGINS:
                    for state, delta in (("null_boundary", -margin), ("preservation", 0.0)):
                        differences, _ = correctness_decisions(
                            rng, simulations, tasks, reps, baseline, baseline + delta
                        )
                        reject = paired_t_reject_greater(differences, -margin)
                        rate, mcse = rate_and_mcse(reject)
                        correctness_rows.append(
                            {
                                "tasks": tasks,
                                "replicates": reps,
                                "baseline": baseline,
                                "margin": margin,
                                "true_delta": delta,
                                "state": state,
                                "noninferiority_rejection_rate": rate,
                                "mcse": mcse,
                            }
                        )

    for tasks in TASK_COUNTS:
        for reps in REPLICATES:
            for correlation in TOKEN_CORRELATIONS:
                for reduction in TOKEN_REDUCTIONS:
                    log_ratios = token_log_ratios(
                        rng, simulations, tasks, reps, correlation, reduction
                    )
                    reject = paired_t_reject_less(
                        log_ratios, math.log(1.0 - TOKEN_SESOI_REDUCTION)
                    )
                    rate, mcse = rate_and_mcse(reject)
                    token_rows.append(
                        {
                            "tasks": tasks,
                            "replicates": reps,
                            "paired_token_correlation": correlation,
                            "relative_token_reduction": reduction,
                            "token_reduction_rejection_rate": rate,
                            "mcse": mcse,
                        }
                    )

    # Joint operating characteristics at the proposed baseline/margin. The
    # shared task factor is carried into token generation with three signed
    # loadings to make the unknown burden/correctness relationship explicit.
    for tasks in TASK_COUNTS:
        for reps in REPLICATES:
            for reduction in TOKEN_REDUCTIONS[1:]:
                for loading in OUTCOME_LOADINGS:
                    differences, shared = correctness_decisions(
                        rng, simulations, tasks, reps, 0.70, 0.70
                    )
                    correctness_pass = paired_t_reject_greater(differences, -0.075)
                    log_ratios = token_log_ratios(
                        rng,
                        simulations,
                        tasks,
                        reps,
                        0.60,
                        reduction,
                        shared_difficulty=shared,
                        outcome_loading=loading,
                    )
                    token_pass = paired_t_reject_less(
                        log_ratios, math.log(1.0 - TOKEN_SESOI_REDUCTION)
                    )
                    joint_pass = correctness_pass & token_pass
                    rate, mcse = rate_and_mcse(joint_pass)
                    joint_rows.append(
                        {
                            "tasks": tasks,
                            "replicates": reps,
                            "baseline": 0.70,
                            "margin": 0.075,
                            "true_correctness_delta": 0.0,
                            "paired_token_correlation": 0.60,
                            "relative_token_reduction": reduction,
                            "correctness_token_task_loading": loading,
                            "correctness_power": float(correctness_pass.mean()),
                            "token_power": float(token_pass.mean()),
                            "joint_power": rate,
                            "mcse": mcse,
                        }
                    )

    return correctness_rows, token_rows, joint_rows


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: dict) -> None:
    """Write canonical UTF-8/LF JSON independent of the host platform."""
    path.write_bytes((json.dumps(payload, indent=2) + "\n").encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("derived"))
    parser.add_argument("--simulations", type=int, default=2000)
    args = parser.parse_args()
    if args.simulations < 1000:
        raise SystemExit("--simulations must be at least 1000")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    correctness, tokens, joint = simulate(args.simulations)
    paths = {
        "correctness": args.output_dir / "SS1-POWER-CORRECTNESS.csv",
        "tokens": args.output_dir / "SS1-POWER-TOKENS.csv",
        "joint": args.output_dir / "SS1-POWER-JOINT.csv",
    }
    write_csv(paths["correctness"], correctness)
    write_csv(paths["tokens"], tokens)
    write_csv(paths["joint"], joint)
    size_validation = selected_null_validation()
    size_path = args.output_dir / "SS1-PRIMARY-SIZE-VALIDATION.json"
    write_json(size_path, size_validation)

    selected_joint = [
        row
        for row in joint
        if row["tasks"] == 120
        and row["replicates"] == 3
        and row["relative_token_reduction"] in (0.10, 0.15, 0.20)
    ]
    summary = {
        "schema_version": "ss1-power-simulation-v1",
        "simulation_seed": SEED,
        "simulations_per_scenario": args.simulations,
        "alpha_each_coprimary": PRIMARY_ALPHA,
        "token_sesoi_reduction": TOKEN_SESOI_REDUCTION,
        "token_design_alternative_reduction": TOKEN_DESIGN_ALTERNATIVE_REDUCTION,
        "multiple_testing_rule": "intersection-union; both co-primary tests must pass",
        "model": {
            "correctness": "task-paired Gaussian-copula Bernoulli replicates",
            "correctness_task_correlation": CORRECTNESS_TASK_CORRELATION,
            "tokens": "paired lognormal replicate totals",
            "token_log_sd": TOKEN_LOG_SD,
            "token_baseline_mean": TOKEN_BASELINE_MEAN,
        },
        "grids": {
            "task_counts": TASK_COUNTS,
            "replicates": REPLICATES,
            "correctness_baselines": BASELINES,
            "noninferiority_margins": MARGINS,
            "paired_token_correlations": TOKEN_CORRELATIONS,
            "relative_token_reductions": TOKEN_REDUCTIONS,
            "correctness_token_task_loadings": OUTCOME_LOADINGS,
        },
        "proposed_design": {
            "tasks": 120,
            "replicates_per_arm": 3,
            "formal_sessions": 720,
            "correctness_margin": 0.075,
            "design_baseline_correctness": 0.70,
            "design_paired_token_correlation": 0.60,
        },
        "selected_joint_sensitivity": selected_joint,
        "primary_size_validation": size_validation,
        "output_sha256": {
            **{name: sha256(path) for name, path in paths.items()},
            "primary_size_validation": sha256(size_path),
        },
        "interpretation_boundary": "Synthetic design sensitivity only; no model sessions or observed study outcomes",
    }
    summary_path = args.output_dir / "SS1-POWER-SUMMARY.json"
    write_json(summary_path, summary)
    print(json.dumps({"status": "PASS", "summary": str(summary_path), **summary["output_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
