#!/usr/bin/env python3
"""P7 - matched-pair interaction power simulation (no model)."""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

OUT = Path("/srv/alva/repos/alva-research-private/reports/e5/paper-design")
RNG = np.random.default_rng(20260905)
FLIPS = RNG.choice([-1.0, 1.0], size=(999, 48))


def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def sim_cell(J, R, q0, adv, burden, idelta, rho, sims, sig_total=0.65, rep_sd=0.35):
    sigma_a = math.sqrt(rho) * sig_total
    sigma_e = math.sqrt(1 - rho) * sig_total
    reject = 0
    total = 0
    gamma_vals = []
    low_means = []
    high_means = []
    for _ in range(sims):
        a = RNG.normal(0.0, sigma_a, J)
        e = RNG.normal(0.0, sigma_e, (J, 2))
        cells = {
            ("T", "LOW"): q0,
            ("H", "LOW"): q0 + adv,
            ("T", "HIGH"): q0 - burden,
            ("H", "HIGH"): q0 - burden + adv + idelta,
        }
        scores = {}
        for (arm, var), p in cells.items():
            p = min(max(p, 0.02), 0.98)
            base = logit(p)
            vi = 0 if var == "LOW" else 1
            arr = []
            for rep in range(R):
                shock = RNG.normal(0.0, rep_sd, J)
                lat = base + a + e[:, vi] + shock
                prob = 1.0 / (1.0 + np.exp(-lat))
                prob = np.clip(prob, 0.02, 0.98)
                arr.append(RNG.binomial(1, prob))
            scores[(arm, var)] = np.mean(np.array(arr), axis=0)
        tlow = scores[("T", "LOW")]
        use = (tlow > 0.08) & (tlow < 0.92)
        n_use = int(use.sum())
        if n_use < 3:
            continue
        total += 1
        d = (
            (scores[("H", "HIGH")] - scores[("T", "HIGH")])
            - (scores[("H", "LOW")] - scores[("T", "LOW")])
        )[use]
        low = (scores[("H", "LOW")] - scores[("T", "LOW")])[use]
        high = (scores[("H", "HIGH")] - scores[("T", "HIGH")])[use]
        obs = float(np.mean(d))
        flips = FLIPS[:, :n_use] @ d / n_use
        p_two = float(np.mean(np.abs(flips) >= abs(obs)))
        reject += int(p_two < 0.05)
        low_m = float(np.mean(low))
        high_m = float(np.mean(high))
        low_means.append(low_m)
        high_means.append(high_m)
        gamma_vals.append(high_m / low_m if low_m > 0.005 else float("nan"))
    if total == 0:
        return None
    g = [x for x in gamma_vals if not math.isnan(x)]
    return {
        "rejection_rate": round(reject / total, 4),
        "sims_used": total,
        "mean_low_diff": round(float(np.mean(low_means)), 4),
        "mean_high_diff": round(float(np.mean(high_means)), 4),
        "median_gamma": round(float(np.median(g)), 3) if g else None,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    adv = 0.10
    burden = 0.25
    sims = 150
    for R in (3, 6):
        for J in (8, 12, 16, 24, 32, 48):
            for rho in (0.4, 0.8):
                for q0 in (0.45, 0.6, 0.75):
                    for idelta in (0.0, 0.05, 0.10, 0.20):
                        r = sim_cell(J, R, q0, adv, burden, idelta, rho, sims)
                        formal = J * 2 * 2 * R
                        calib = J * 2 * 2  # TEXT-only calibration, 2 reps/variant
                        gamma_target = (adv + idelta) / adv if idelta > 0 else 1.0
                        rows.append(
                            {
                                "problems_J": J,
                                "replicates_R": R,
                                "base_TEXT_LOW_pass_q0": q0,
                                "main_adv": adv,
                                "LOW_burden_drop": burden,
                                "interaction_delta": idelta,
                                "gamma_target": round(gamma_target, 2),
                                "rho_within_pair": rho,
                                "rejection_rate_alpha_05": r["rejection_rate"] if r else None,
                                "sims_used": r["sims_used"] if r else 0,
                                "mean_low_diff": r["mean_low_diff"] if r else None,
                                "mean_high_diff": r["mean_high_diff"] if r else None,
                                "median_estimated_gamma": r["median_gamma"] if r else None,
                                "expected_formal_sessions": formal,
                                "expected_calibration_sessions": calib,
                            }
                        )
    with open(OUT / "P7-POWER-RESULTS.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("rows", len(rows))
    print(json.dumps(rows[:8], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
