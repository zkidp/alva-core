#!/usr/bin/env python3
"""Synthetic, zero-model V2 power and null-boundary requalification."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

SEED = 2026090601
SIZE_STUDIES = 100_000
POWER_STUDIES = 50_000
SS1_TOKEN_LOG_SD = 0.45  # frozen SS1 planning-model value


def paired_greater(values: np.ndarray, null: float, alpha: float) -> np.ndarray:
    mean = values.mean(1); se = values.std(1, ddof=1) / math.sqrt(values.shape[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        statistic = (mean - null) / se
    statistic = np.where(se == 0, np.where(mean > null, np.inf, -np.inf), statistic)
    return statistic > stats.t.ppf(1 - alpha, values.shape[1] - 1)


def paired_less(values: np.ndarray, null: float, alpha: float) -> np.ndarray:
    return paired_greater(-values, -null, alpha)


def rate(decisions: np.ndarray) -> dict:
    value = float(decisions.mean()); mcse = math.sqrt(value * (1 - value) / decisions.size)
    return {"rate": value, "mcse": mcse, "upper_mc_95": value + 1.96 * mcse,
            "rejections": int(decisions.sum()), "studies": int(decisions.size)}


def paired_binary(rng, studies, tasks, reps, baseline, delta, corr, heterogeneity):
    task_p = baseline + rng.uniform(-heterogeneity, heterogeneity, (studies, tasks, 1))
    p0 = np.clip(task_p, .02, .98); p1 = np.clip(task_p + delta, .02, .98)
    shared = rng.standard_normal((studies, tasks, reps)); scale = math.sqrt(corr)
    z0 = scale * shared + math.sqrt(1 - corr) * rng.standard_normal(shared.shape)
    z1 = scale * shared + math.sqrt(1 - corr) * rng.standard_normal(shared.shape)
    y0 = z0 <= stats.norm.ppf(p0); y1 = z1 <= stats.norm.ppf(p1)
    return y1.mean(2) - y0.mean(2)


def ss3_binary(rng, studies, baseline, delta, corr, heterogeneity, interleaving_spread):
    tasks, interleavings, sessions = 72, 3, 2
    task_p = baseline + rng.uniform(-heterogeneity, heterogeneity, (studies, tasks, 1, 1))
    offsets = np.array([-interleaving_spread, 0.0, interleaving_spread])[None, None, :, None]
    p0 = np.clip(task_p + offsets, .02, .88)
    p1 = np.clip(p0 + delta, .02, .98)
    shape = (studies, tasks, interleavings, sessions)
    shared = rng.standard_normal(shape); scale = math.sqrt(corr)
    z0 = scale * shared + math.sqrt(1 - corr) * rng.standard_normal(shape)
    z1 = scale * shared + math.sqrt(1 - corr) * rng.standard_normal(shape)
    return (z1 <= stats.norm.ppf(p1)).mean((2, 3)) - (z0 <= stats.norm.ppf(p0)).mean((2, 3))


def batches(total, size=1000):
    done = 0
    while done < total:
        current = min(size, total - done); yield current; done += current


def collect_binary(rng, total, generator, null, alpha):
    decisions = []
    for n in batches(total): decisions.append(paired_greater(generator(n), null, alpha))
    return rate(np.concatenate(decisions))


def collect_token(rng, total, tasks, mean, sd, null, alpha):
    decisions = []
    for n in batches(total):
        values = rng.normal(mean, sd, (n, tasks))
        decisions.append(paired_less(values, null, alpha))
    return rate(np.concatenate(decisions))


def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--output", type=Path, required=True); args = parser.parse_args()
    rng = np.random.default_rng(SEED); results = {}

    ss1_size = []
    for baseline in (.55, .70, .85):
        for corr in (.25, .55, .80):
            correctness = collect_binary(rng, SIZE_STUDIES,
                lambda n, b=baseline, c=corr: paired_binary(rng, n, 120, 3, b, -.075, c, .10), -.075, .04)
            token = collect_token(rng, SIZE_STUDIES, 120, math.log(.90), SS1_TOKEN_LOG_SD, math.log(.90), .04)
            ss1_size.append({"baseline": baseline, "correlation": corr, "correctness": correctness, "tokens": token})
    ss1_correct_power = collect_binary(rng, POWER_STUDIES,
        lambda n: paired_binary(rng, n, 120, 3, .70, 0.0, .55, .10), -.075, .04)
    ss1_token_power = collect_token(rng, POWER_STUDIES, 120, math.log(.80), SS1_TOKEN_LOG_SD, math.log(.90), .04)
    results["SS1-V2"] = {"alpha": .04, "tasks": 120, "replicates": 3,
        "null_boundary_scenarios": ss1_size,
        "design_power": {"correctness_delta": 0.0, "token_ratio": .80, "token_log_sd": SS1_TOKEN_LOG_SD,
                         "correctness": ss1_correct_power, "tokens": ss1_token_power,
                         "intersection_union_lower_bound": min(ss1_correct_power["rate"], ss1_token_power["rate"])}}

    ss2_size = []
    for baseline in (.50, .65, .80):
        for corr in (.25, .55, .80):
            observed = collect_binary(rng, SIZE_STUDIES,
                lambda n, b=baseline, c=corr: paired_binary(rng, n, 96, 3, b, .05, c, .10), .05, .05)
            ss2_size.append({"baseline": baseline, "correlation": corr, "primary": observed})
    ss2_power = collect_binary(rng, POWER_STUDIES,
        lambda n: paired_binary(rng, n, 96, 3, .65, .15, .55, .10), .05, .05)
    results["SS2-V2"] = {"alpha": .05, "tasks": 96, "replicates": 3,
        "null_boundary_scenarios": ss2_size, "design_power": {"true_gain": .15, "primary": ss2_power}}

    ss3_size = []
    for heterogeneity in (.05, .15, .25):
        for corr in (.25, .55, .80):
            for spread in (.00, .08):
                observed = collect_binary(rng, SIZE_STUDIES,
                    lambda n, h=heterogeneity, c=corr, s=spread: ss3_binary(rng, n, .60, .10, c, h, s), .10, .05)
                ss3_size.append({"task_heterogeneity": heterogeneity, "session_correlation": corr,
                                 "interleaving_spread": spread, "primary": observed})
    ss3_power = collect_binary(rng, POWER_STUDIES,
        lambda n: ss3_binary(rng, n, .60, .25, .55, .15, .08), .10, .05)
    results["SS3-V2"] = {"alpha": .05, "tasks": 72, "interleavings": 3, "sessions_per_interleaving": 2,
        "null_boundary_scenarios": ss3_size,
        "design_power": {"true_gain": .25, "task_heterogeneity": .15, "interleaving_spread": .08, "primary": ss3_power}}

    maximum_size = {
        "SS1-V2_correctness": max(x["correctness"]["upper_mc_95"] for x in ss1_size),
        "SS1-V2_tokens": max(x["tokens"]["upper_mc_95"] for x in ss1_size),
        "SS2-V2": max(x["primary"]["upper_mc_95"] for x in ss2_size),
        "SS3-V2": max(x["primary"]["upper_mc_95"] for x in ss3_size),
    }
    size_pass = maximum_size["SS1-V2_correctness"] <= .05 and maximum_size["SS1-V2_tokens"] <= .05 \
        and maximum_size["SS2-V2"] <= .06 and maximum_size["SS3-V2"] <= .06
    power_pass = min(ss1_correct_power["rate"], ss1_token_power["rate"], ss2_power["rate"], ss3_power["rate"]) >= .80
    report = {"schema_version": "alva-substrate-v2-statistical-requalification-v1",
        "status": "PASS" if size_pass and power_pass else "HOLD",
        "simulation_seed": SEED, "seed_scope": "synthetic statistical simulation only; never candidate derivation",
        "size_studies_per_scenario": SIZE_STUDIES, "power_studies_per_design_point": POWER_STUDIES,
        "primary_test": "one-sided paired task-level t test",
        "size_acceptance": {"SS1_alpha_004_upper_mc_cap": .05, "SS2_SS3_alpha_005_upper_mc_cap": .06},
        "power_acceptance": .80, "maximum_null_boundary_upper_mc_95": maximum_size,
        "results": results, "size_pass": size_pass, "power_pass": power_pass,
        "observed_model_outcomes": 0, "model_calls": 0}
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": report["status"], "maximum_size": maximum_size,
                      "power": {"SS1_correctness": ss1_correct_power["rate"], "SS1_tokens": ss1_token_power["rate"],
                                "SS2": ss2_power["rate"], "SS3": ss3_power["rate"]}}, indent=2))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__": raise SystemExit(main())
