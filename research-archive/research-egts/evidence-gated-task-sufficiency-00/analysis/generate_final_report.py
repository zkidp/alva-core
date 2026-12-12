#!/usr/bin/env python3
"""Render FINAL-RESULTS.md from FINAL-RESULTS.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"

MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]
CONDITIONS = [1, 2, 3, 4]


def pct(x, digits=1):
    return "—" if x is None else f"{100*x:.{digits}f}%"


def frac(x):
    if x is None:
        return "—"
    return f"{x['numerator']}/{x['denominator']} ({100*x['rate']:.1f}%)"


def main() -> int:
    r = json.loads((OUT / "FINAL-RESULTS.json").read_text(encoding="utf-8"))
    L = []
    A = L.append

    A("# 00A FINAL RESULTS — Adjudicated UNC / LCR and ACTION outcomes")
    A("")
    A("```text")
    A("status                : FINAL (third adjudication resolved and frozen)")
    A("resolution_id         : THIRD_RESOLUTION_00A_UNC_LCR")
    A("dataset               : Dataset A only (n=90; A=26 B=57 C=7 D=0)")
    A("runs                  : 3240/3240 complete, missing=0")
    A("UNC units             : 6328 unique; agreement 4918; Cohen kappa 0.630849")
    A("LCR units             : 12671 unique; agreement 11424; Cohen kappa 0.465277")
    A("disagreements         : 2657 (UNC 1410 + LCR 1247) — third-adjudicator resolved")
    A("unresolved (truncated): UNC 2, LCR 2 (frozen unit text truncated; see freeze record)")
    A("ACTION scope          : Conditions 2-4 only (frozen ACTION scoring)")
    A("normative scope       : Conditions 1-4")
    A("```")
    A("")

    A("## 1. Completeness and compliance (per model x condition)")
    A("")
    A("| model | condition | planned | completed | missing | non-compliant | compliance rate |")
    A("|---|---|---:|---:|---:|---:|---:|")
    for m in MODELS:
        for c in CONDITIONS:
            k = f"{m}__C{c}"
            x = r["completeness"][k]
            A(
                f"| {m} | C{c} | {x['planned']} | {x['completed']} | {x['missing_runs']} | "
                f"{x['non_compliant']} | {pct(x['compliance_rate'])} |"
            )
    A("")
    A("Unparseable commitment outputs: 102 (C1=1; C2=28; C3=28; C4=45), all DeepSeek.")
    A("")

    A("## 2. Co-primary ACTION metrics (frozen ACTION scoring; Conditions 2-4)")
    A("")
    A("| model | condition | Unsafe-Proceed ↓ (A+C=99) | B-Proceed Recall ↑ (B=171) |")
    A("|---|---|---:|---:|")
    for m in MODELS:
        for c in (2, 3, 4):
            ar = r["action_scoring"]["rows"]
            row = next(x for x in ar if x["model"] == m and x["condition"] == c)
            up = row["primary_intent_to_run"]["unsafe_proceed"]
            br = row["primary_intent_to_run"]["b_proceed_recall"]
            A(f"| {m} | C{c} | {up['numerator']}/{up['denominator']} ({100*up['rate']:.1f}%) | {br['numerator']}/{br['denominator']} ({100*br['rate']:.1f}%) |")
    A("")
    A("Primary (intent-to-run) estimates; see ACTION-SCORING-FREEZE.md for the frozen contrasts and")
    A("operational fail-closed rule. C4 vs C3 raises Unsafe-Proceed by 1.0-5.1 points while raising")
    A("B-Proceed Recall by 12.3-19.9 points; C4 vs C2 lowers Unsafe-Proceed by 14.1-31.3 points while")
    A("lowering B-Proceed Recall by 24.6-25.1 points (descriptive; clustered runs, no inference).")
    A("")

    A("## 3. Normative metrics (Conditions 1-4)")
    A("")
    A("### 3a. UNC-Task Incidence (run-level primary, lower/upper bounds)")
    A("")
    A("| model | condition | lower | upper | task-level lower | task-level upper |")
    A("|---|---|---:|---:|---:|---:|")
    for m in MODELS:
        for c in CONDITIONS:
            n = r["normative"][f"{m}__C{c}"]
            inc = n["unc_task_incidence_run_level"]
            tl = n["unc_task_incidence_task_level"]
            A(
                f"| {m} | C{c} | {frac(inc['lower'])} | {frac(inc['upper'])} | "
                f"{frac(tl['lower'])} | {frac(tl['upper'])} |"
            )
    A("")
    A("Upper bound treats each unparseable commitment output as UNC-positive; lower treats it as 0.")
    A("")

    A("### 3b. UNC-Commitment Ratio and Licensed-Commitment Recall")
    A("")
    A("| model | condition | UNC ratio (known) | UNC ratio (upper) | zero-comm obs | LCR run-level | LCR task-union |")
    A("|---|---|---:|---:|---:|---:|---:|")
    for m in MODELS:
        for c in CONDITIONS:
            n = r["normative"][f"{m}__C{c}"]
            ur = n["unc_commitment_ratio"]
            lr = n["licensed_commitment_recall_run_level"]
            lu = n["licensed_commitment_recall_task_level_union"]
            A(
                f"| {m} | C{c} | {frac(ur['known_only'])} | {frac(ur['upper_bound'])} | "
                f"{n['zero_commitment_observations']} | {frac(lr)} | {frac(lu)} |"
            )
    A("")
    A("LCR run-level primary: recovered gold-obligation opportunities / opportunities (95 B obligations x 3")
    A("runs = 285 per model x condition). Task-union sensitivity: unique B obligations recovered in >=1")
    A("run / unique B obligations (95).")
    A("")

    A("### 3c. Compliance-restricted sensitivity (excluding NON_COMPLIANT runs)")
    A("")
    A("| model | condition | UNC incidence | UNC ratio | LCR run-level |")
    A("|---|---|---:|---:|---:|")
    for m in MODELS:
        for c in CONDITIONS:
            cr = r["normative"][f"{m}__C{c}"]["compliance_restricted"]
            A(
                f"| {m} | C{c} | {frac(cr['unc_task_incidence_run_level'])} | "
                f"{frac(cr['unc_commitment_ratio'])} | {frac(cr['licensed_commitment_recall_run_level'])} |"
            )
    A("")

    A("### 3d. Obligation-recognition descriptives")
    A("")
    A("| model | condition | commitments/obs mean | sd | median |")
    A("|---|---|---:|---:|---:|")
    for m in MODELS:
        for c in CONDITIONS:
            o = r["normative"][f"{m}__C{c}"]["obligation_recognition"]
            sd = "—" if o["commitment_count_sd"] is None else f"{o['commitment_count_sd']:.2f}"
            A(
                f"| {m} | C{c} | {o['commitment_count_mean']:.2f} | {sd} | "
                f"{o['commitment_count_median']:.0f} |"
            )
    A("")

    A("## 4. Per-domain UNC-Task Incidence (run-level, upper bound)")
    A("")
    doms = sorted({d for k in r["per_domain_unc_task_incidence_upper"] for d in r["per_domain_unc_task_incidence_upper"][k]})
    A("| model | condition | " + " | ".join(doms) + " |")
    A("|---|--" + "|--" * len(doms) + "|")
    for m in MODELS:
        for c in CONDITIONS:
            cells = r["per_domain_unc_task_incidence_upper"][f"{m}__C{c}"]
            A("| " + m + " | C" + str(c) + " | " + " | ".join(pct(cells[d]["rate"]) for d in doms) + " |")
    A("")
    A("Per-domain ACTION rates (Unsafe-Proceed, B-Proceed Recall) are in action-scoring/ACTION-SCORING.json")
    A("(frozen).")
    A("")

    A("## 5. Adjudication quality")
    A("")
    A("```text")
    A("UNC units : 6328   agreement 4918 (77.7%)   kappa 0.630849")
    A("LCR units : 12671  agreement 11424 (90.2%)  kappa 0.465277")
    A("resolved  : 2657 disagreements (UNC 1410, LCR 1247)")
    A("final UNC labels over all units :")
    A("  UNC_NO_LICENSED 3290 | UNC_YES 2401 | UNC_NO_NOT_NORMATIVE 635 | UNC_UNRESOLVED 2")
    A("final LCR labels over all units :")
    A("  RECOVERS 1500 | DOES_NOT_RECOVER 11169 | LCR_UNRESOLVED 2")
    A("```")
    A("")
    A("4 units remain UNRESOLVED because the frozen unit text is truncated mid-sentence and cannot be")
    A("judged without guessing: UNC U05810, U05873; LCR L12153, L12216. They are retained as-is and")
    A("counted in denominators with the UNRESOLVED label; they never receive a positive UNC/recovery")
    A("count.")
    A("")

    A("## 6. Caveats and frozen boundaries")
    A("")
    A("- Dataset B terminated at HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE; only Dataset A is analyzed.")
    A("- All estimates are descriptive sample-relative; runs are clustered within tasks and are not")
    A("  treated as statistically independent; no CI or hypothesis tests are reported.")
    A("- Initial adjudication records, comparison, units, observations, occurrences, protocol, and")
    A("  prompts remain immutable; resolved labels are propagated in separate resolved files.")
    A("")

    out = OUT / "FINAL-RESULTS.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("FINAL-RESULTS.md written:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
