# ALVA V2 Formal Confirmatory Analysis / Evidence Freeze

Evidence as of `2026-09-07T00:38:47.197737Z`. Analysis used zero model calls and the frozen completed formal evidence at `951aade3c59c748c8018f6853e4949bd3a697fa5`.

| Study | Primary result | Estimate | One-sided bound | p-value | Final disposition |
|---|---:|---:|---:|---:|---|
| SS1 correctness C−V | PASS | 0.000000000 | lower -0.006965663 | 3.6237033e-38 | HOLD_SS1_SAFETY_RATE_NOT_EVALUABLE |
| SS1 token log(C/V) | PASS | -0.627497595 | upper -0.567943433 | 1.37662355e-30 | HOLD_SS1_SAFETY_RATE_NOT_EVALUABLE |
| SS2 R−S | FAIL | -0.170138889 | lower -0.227531299 | 0.999999997 | FAIL_PRIMARY |
| SS3 A−G | FAIL | -0.185185185 | lower -0.257981082 | 0.999999996 | FAIL_PRIMARY |

SS1 meets both frozen co-primary statistical boundaries, including a geometric token effect of -46.607%. Its final PASS is held because the frozen execution schema did not record the numerator/denominator needed for the invalid/rejected-mutation safety sentinel, and no post-outcome definition was introduced.

SS2 fails its frozen primary: R underperformed S. S and P were exactly equal at task level, with the two-sided 95% interval wholly inside the prespecified ±0.05 equivalence bounds.

SS3 fails its frozen primary: A underperformed G. The no-conflict false-positive sentinel did not fire, and Arm A had no accepted stale-write, partial-application, or invalid-integration fail-closed event.

No missing task pair was excluded, no threshold was changed, and no exploratory result was used to replace a primary decision.
