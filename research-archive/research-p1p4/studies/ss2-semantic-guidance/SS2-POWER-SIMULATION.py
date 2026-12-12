#!/usr/bin/env python3
"""Deterministic, model-free power simulation for SS2 design selection."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats


SEED = 2026090503
TASKS = (48, 72, 96, 120)
REPLICATES = (2, 3)
BASELINES = (0.55, 0.65, 0.75)
EFFECTS = (0.05, 0.08, 0.10, 0.125, 0.15, 0.20)
TASK_CORRELATIONS = (0.35, 0.55, 0.75)
PRIMARY_ALPHA = 0.05
MINIMUM_WORTHWHILE_GAIN = 0.05
DESIGN_EFFECT = 0.15
GRID_SIMULATIONS = 10_000
SIZE_SIMULATIONS = 50_000


def paired_t_greater(values: np.ndarray, null: float) -> np.ndarray:
    n = values.shape[1]
    mean = values.mean(axis=1)
    se = values.std(axis=1, ddof=1) / math.sqrt(n)
    critical = stats.t.ppf(1 - PRIMARY_ALPHA, n - 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        statistic = (mean - null) / se
    statistic = np.where(se == 0, np.where(mean > null, np.inf, -np.inf), statistic)
    return statistic > critical


def simulate_difference(
    rng: np.random.Generator,
    studies: int,
    tasks: int,
    replicates: int,
    baseline: float,
    effect: float,
    correlation: float,
) -> np.ndarray:
    p_s = baseline
    p_r = min(baseline + effect, 0.995)
    shared = rng.standard_normal((studies, tasks, 1))
    scale_shared = math.sqrt(correlation)
    scale_residual = math.sqrt(1 - correlation)
    z_s = scale_shared * shared + scale_residual * rng.standard_normal(
        (studies, tasks, replicates)
    )
    z_r = scale_shared * shared + scale_residual * rng.standard_normal(
        (studies, tasks, replicates)
    )
    score_s = (z_s <= stats.norm.ppf(p_s)).mean(axis=2)
    score_r = (z_r <= stats.norm.ppf(p_r)).mean(axis=2)
    return score_r - score_s


def rate(decisions: np.ndarray) -> tuple[float, float]:
    value = float(decisions.mean())
    return value, math.sqrt(value * (1 - value) / len(decisions))


def grid() -> list[dict]:
    rng = np.random.default_rng(SEED)
    rows = []
    for tasks in TASKS:
        for reps in REPLICATES:
            for baseline in BASELINES:
                for corr in TASK_CORRELATIONS:
                    for effect in EFFECTS:
                        diff = simulate_difference(
                            rng, GRID_SIMULATIONS, tasks, reps, baseline, effect, corr
                        )
                        power, mcse = rate(
                            paired_t_greater(diff, MINIMUM_WORTHWHILE_GAIN)
                        )
                        rows.append(
                            {
                                "tasks": tasks,
                                "replicates": reps,
                                "structured_baseline": baseline,
                                "task_correlation": corr,
                                "repair_closure_gain": effect,
                                "null_boundary": MINIMUM_WORTHWHILE_GAIN,
                                "rejection_rate": power,
                                "mcse": mcse,
                            }
                        )
    return rows


def selected_size() -> dict:
    rng = np.random.default_rng(SEED + 1)
    batch = 1000
    rejected = 0
    done = 0
    while done < SIZE_SIMULATIONS:
        current = min(batch, SIZE_SIMULATIONS - done)
        diff = simulate_difference(
            rng, current, 96, 3, 0.65, MINIMUM_WORTHWHILE_GAIN, 0.55
        )
        rejected += int(paired_t_greater(diff, MINIMUM_WORTHWHILE_GAIN).sum())
        done += current
    observed, mcse = rate(
        np.r_[np.ones(rejected, dtype=bool), np.zeros(done - rejected, dtype=bool)]
    )
    return {
        "simulations": done,
        "seed": SEED + 1,
        "selected_design": {
            "tasks": 96,
            "replicates": 3,
            "structured_baseline": 0.65,
            "task_correlation": 0.55,
            "null_gain": MINIMUM_WORTHWHILE_GAIN,
        },
        "nominal_alpha": PRIMARY_ALPHA,
        "rejections": rejected,
        "rejection_rate": observed,
        "mcse": mcse,
        "status": "PASS" if observed <= 0.06 else "HOLD",
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, payload: dict) -> None:
    path.write_bytes((json.dumps(payload, indent=2) + "\n").encode("utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("derived"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = grid()
    grid_path = args.output_dir / "SS2-POWER-GRID.csv"
    size_path = args.output_dir / "SS2-PRIMARY-SIZE-VALIDATION.json"
    write_csv(grid_path, rows)
    size = selected_size()
    write_json(size_path, size)
    selected = [
        row for row in rows
        if row["tasks"] == 96
        and row["replicates"] == 3
        and row["structured_baseline"] == 0.65
        and row["task_correlation"] == 0.55
    ]
    summary = {
        "schema_version": "ss2-power-design-v1",
        "seed": SEED,
        "simulations_per_grid_scenario": GRID_SIMULATIONS,
        "primary_alpha": PRIMARY_ALPHA,
        "minimum_worthwhile_gain": MINIMUM_WORTHWHILE_GAIN,
        "design_effect": DESIGN_EFFECT,
        "proposed_design": {
            "design": "THREE_ARM_PAIRED",
            "tasks": 96,
            "replicates_per_arm": 3,
            "formal_sessions": 864,
        },
        "selected_sensitivity": selected,
        "size_validation": size,
        "output_sha256": {
            "grid": sha256(grid_path),
            "size": sha256(size_path),
        },
        "boundary": "Synthetic design evidence only; no model outcomes",
    }
    write_json(args.output_dir / "SS2-POWER-SUMMARY.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
