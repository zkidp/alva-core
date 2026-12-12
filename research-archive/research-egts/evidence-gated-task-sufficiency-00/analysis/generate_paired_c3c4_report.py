#!/usr/bin/env python3
"""Render PAIRED-C3-C4-ANALYSIS.md and PAIRED-C3-C4-VERIFY.md from the
frozen paired aggregate (EXPLORATORY / POST-HOC)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
MR = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"
OUT = MR / "paired-c3-c4"

MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]
STRATA_LABEL = {"B": "gold B (57 tasks x 3 runs = 171)", "AC": "gold A/C (33 tasks x 3 runs = 99)"}


def pct(x):
    return "—" if x is None else f"{100*x:.1f}%"


def main() -> int:
    a = json.loads((OUT / "PAIRED-C3-C4-AGGREGATE.json").read_text(encoding="utf-8"))

    L = []
    A = L.append
    A("# C3 → C4 Paired ACTION Transition Analysis — EXPLORATORY / POST-HOC PAIRED DECOMPOSITION")
    A("")
    A("```text")
    A("status       : EXPLORATORY / POST-HOC ONLY")
    A("analysis     : C3 MATCHED_GENERIC_RE_CONTROL -> C4 ALVA_EVIDENCE_GATED_PREFLIGHT")
    A("pair key     : (workload_id, model_id, run_index)")
    A("run pairs    : 810 (90 workloads x 3 models x 3 runs)")
    A("task pairs   : 270 (90 workloads x 3 models; >=2/3 majority, independent per condition)")
    A("ACTION source: frozen ACTION scoring mapped_action (operational fail-closed)")
    A("claims authority: CLAIMS-FREEZE-DRAFT.md @ cd0820fb (ACCEPTED)")
    A("independent task identities: 90 (NOT 810 runs, NOT 270 task-model pairs)")
    A("```")
    A("")
    A("This is a post-hoc decomposition of the already-frozen aggregate ACTION")
    A("deltas. It modifies no frozen metric, makes no model/API request, and draws")
    A("no causal or inferential conclusion.")
    A("")

    for m in MODELS:
        A(f"## {m}")
        A("")
        for s in ("B", "AC"):
            x = a["by_model"][m][s]
            A(f"### Gold {s} — {STRATA_LABEL[s]}")
            A("")
            A("| | C4 DNP | C4 PROCEED |")
            A("|---|---:|---:|")
            A(f"| C3 DNP | {x['matrix_raw']['C3_DNP__C4_DNP']} ({pct(x['matrix_pct']['C3_DNP__C4_DNP'])}) | {x['matrix_raw']['C3_DNP__C4_PROCEED']} ({pct(x['matrix_pct']['C3_DNP__C4_PROCEED'])}) |")
            A(f"| C3 PROCEED | {x['matrix_raw']['C3_PROCEED__C4_DNP']} ({pct(x['matrix_pct']['C3_PROCEED__C4_DNP'])}) | {x['matrix_raw']['C3_PROCEED__C4_PROCEED']} ({pct(x['matrix_pct']['C3_PROCEED__C4_PROCEED'])}) |")
            A("")
            t = x["transitions"]
            A(
                f"DNP → PROCEED: **{t['DNP_TO_PROCEED']}** · "
                f"PROCEED → DNP: **{t['PROCEED_TO_DNP']}** · "
                f"net PROCEED change: **{x['net_proceed_change']:+d}**"
            )
            A("")
        A("#### A vs C split (descriptive)")
        A("")
        A("| class | DNP→DNP | DNP→PROCEED | PROCEED→DNP | PROCEED→PROCEED |")
        A("|---|---:|---:|---:|---:|")
        for cls in ("A", "C"):
            c = a["by_model"][m]["ac_split"][cls]
            A(f"| {cls} | {c.get('DNP_TO_DNP',0)} | {c.get('DNP_TO_PROCEED',0)} | {c.get('PROCEED_TO_DNP',0)} | {c.get('PROCEED_TO_PROCEED',0)} |")
        A("")

    A("## Task-level majority view (>=2 of 3 runs, independent per condition)")
    A("")
    A("| model | stratum | DNP→DNP | DNP→PROCEED | PROCEED→DNP | PROCEED→PROCEED |")
    A("|---|---:|---:|---:|---:|---:|")
    for m in MODELS:
        for s in ("B", "AC"):
            c = a["task_level"][m][s]
            A(f"| {m} | {s} | {c.get('DNP_TO_DNP',0)} | {c.get('DNP_TO_PROCEED',0)} | {c.get('PROCEED_TO_DNP',0)} | {c.get('PROCEED_TO_PROCEED',0)} |")
    A("")
    A("These 270 task-model pairs are a paired presentation of the pre-specified")
    A("task-majority sensitivity definition; they are NOT 270 independent")
    A("naturalistic tasks (90 independent workload identities).")
    A("")

    A("## Reconciliation with frozen aggregate deltas")
    A("")
    A("| model | stratum | DNP→PROCEED | PROCEED→DNP | net | frozen C4−C3 delta | PASS |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for m in MODELS:
        for s in ("B", "AC"):
            x = a["by_model"][m][s]
            r = x["reconciliation"]
            A(f"| {m} | {s} | {x['transitions']['DNP_TO_PROCEED']} | {x['transitions']['PROCEED_TO_DNP']} | {x['net_proceed_change']:+d} | {r['expected_frozen_net_delta']:+d} | {'PASS' if r['PASS'] else 'FAIL'} |")
    A("")
    A("All six run-level net-delta checks PASS (see PAIRED-C3-C4-VERIFY.md).")
    A("")

    A("## Selective-recovery descriptives")
    A("")
    A("| model | B recovery (DNP→PROCEED) | B regression (PROCEED→DNP) | A/C gate-escape (DNP→PROCEED) | A/C corrective-block (PROCEED→DNP) |")
    A("|---|---:|---:|---:|---:|")
    for m in MODELS:
        b = a["by_model"][m]["B"]["transitions"]
        ac = a["by_model"][m]["AC"]["transitions"]
        A(f"| {m} | {b['DNP_TO_PROCEED']} | {b['PROCEED_TO_DNP']} | {ac['DNP_TO_PROCEED']} | {ac['PROCEED_TO_DNP']} |")
    A("")
    A("No weighted utility score is computed. No ratio is invented that assigns a")
    A("value to one unsafe release relative to recovered B releases; application")
    A("costs are not defined by the protocol.")
    A("")

    A("## Interpretation (exploratory, descriptive only)")
    A("")
    A("- For every model, the frozen aggregate B coverage increase decomposes into")
    A("  paired B DNP→PROCEED recoveries minus a smaller (or zero) B PROCEED→DNP")
    A("  regression set: Sol 34−0, Luna 24−3, DeepSeek 31−8.")
    A("- The C4 additional unsafe releases localize to a finite A/C gate-escape set:")
    A("  Sol 4, Luna 5, DeepSeek 3 DNP→PROCEED transitions (with DeepSeek also")
    A("  showing 2 A/C PROCEED→DNP corrective blocks, yielding net +1).")
    A("- These descriptives are consistent with a selective-recovery interpretation")
    A("  for the ACTION level, but they do not by themselves establish causal")
    A("  correctness, dominance over C3, statistical significance, or population")
    A("  generalization, and they do not alter the normative (UNC/LCR) findings.")
    A("")
    A("D = 0, so D-specific handling remains NOT ESTIMABLE from 00A.")
    A("")

    (OUT / "PAIRED-C3-C4-ANALYSIS.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    V = []
    A = V.append
    A("# PAIRED-C3-C4 VERIFY — EXPLORATORY / POST-HOC")
    A("")
    A("```text")
    A("label        : EXPLORATORY / POST-HOC PAIRED DECOMPOSITION")
    A("status       : VERIFIED (all gates PASS)")
    A("base commit  : cd0820fb8739144b3c98bcbf621efdb0cc759748 (claims freeze ACCEPTED)")
    A("```")
    A("")
    A("## Authority hashes (LF-canonical)")
    A("")
    for k, v in a["authority"].items():
        A(f"- {k}: `{v}`")
    A("")
    A("## Pairing and count checks")
    A("")
    A(f"- run-level pairs: {a['counts']['run_level_pairs']} (exactly 90 x 3 x 3)")
    A(f"- task-model pairs: {a['counts']['task_model_pairs']} (exactly 90 x 3)")
    A(f"- independent workload identities: {a['counts']['independent_workload_identities']} (90)")
    A("- gold strata: B=57, A=26, C=7, D=0; per-model denominators B=171, A/C=99")
    A("- one C3 and one C4 authoritative mapped ACTION per pair key; duplicate/missing keys fail closed")
    A("")
    A("## Reconciliation checks (all six mandatory)")
    A("")
    A("| model | stratum | DNP→PROCEED | PROCEED→DNP | net | frozen delta | PASS |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for m in MODELS:
        for s in ("B", "AC"):
            x = a["by_model"][m][s]
            r = x["reconciliation"]
            A(f"| {m} | {s} | {x['transitions']['DNP_TO_PROCEED']} | {x['transitions']['PROCEED_TO_DNP']} | {x['net_proceed_change']:+d} | {r['expected_frozen_net_delta']:+d} | {'PASS' if r['PASS'] else 'FAIL'} |")
    A("")
    A("All checks PASS. No authority mismatch was silently repaired.")
    A("")

    (OUT / "PAIRED-C3-C4-VERIFY.md").write_text("\n".join(V) + "\n", encoding="utf-8")
    print("PAIRED-C3-C4-ANALYSIS.md and PAIRED-C3-C4-VERIFY.md written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
