# P7 — Decision Memo

**Record:** `E5_P7_DECISION_MEMO_01`

**Question.** Is a new repaired-migrate study (functional `migrate_signature`; interaction estimand Gamma) scientifically and economically justified now?

**Design summary.** Matched LOW/HIGH variants per problem; TEXT-only admission calibration; bidirectional fidelity gate; interaction test on per-problem contrast; formal estimate excludes calibration.

**Power evidence.**

- Power ≥ 0.8 only at J = 48 problems × R = 6 replicates × δ = 0.20 (≈Gamma 3), q0 = 0.45–0.60: 0.82–0.93 power, 1152 formal sessions (+192 calibration).
- At δ = 0.10 (≈Gamma 2) the maximum power across the grid is below 0.8.
- Type-I error is approximately calibrated under Gamma = 1; the estimand is identifiable, so the problem is statistical cost, not identifiability.

**Cost evidence.** 1152 formal sessions at E5-scale cost (median ≈62k tokens/session) corresponds to ≈71M tokens; calibration adds ~192 sessions. This is roughly the size of the entire E5 primary workload for a single-family interaction contrast.

**Judgment.** The hypothesis remains scientifically plausible and the design is identifiable, but at plausible interaction magnitudes the study is underpowered at feasible sizes, and reaching 80% power requires a very large, expensive pool plus an engineered coordination contrast (δ ≥ 0.20) that has not yet been demonstrated in TEXT-only calibration. Under the stated design assumptions and budget, the study is not currently justified to execute.

B. NEW STUDY CURRENTLY UNDERPOWERED / TOO EXPENSIVE
