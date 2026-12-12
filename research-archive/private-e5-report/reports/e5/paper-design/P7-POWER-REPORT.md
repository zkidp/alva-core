# P7 — Matched-Pair Interaction Power Report

**Record:** `E5_P7_POWER_REPORT_01`

**Method.** Monte Carlo (150 datasets per design cell; deterministic seed 20260905). DGP per matched problem pair:

- shared problem-level intercept (within-pair correlation ρ);
- LOW/HIGH coordination variants with a common TEXT difficulty drop of 0.25 (task-score scale);
- HYBRID main advantage 0.10 (TEXT-LOW baseline);
- interaction increment δ ∈ {0, .05, .10, .20} on HIGH-HYBRID;
- floor/ceiling handled by logit bounds and usable-problem filtering (TEXT-LOW mean score in (0.08, 0.92));
- 3 or 6 replicates per cell, task score = replicate PASS fraction;
- test: two-sided sign-flip permutation on the per-problem interaction contrast
  `d = (H−T)_HIGH − (H−T)_LOW`; α = 0.05.

## Headline results

- **Power ≥ 0.8 occurs in only 3 of 288 cells**, all at J = 48 problems, R = 6 replicates, δ = 0.20 (≈ Gamma 3 under the DGP), q0 = 0.45–0.60:
  - q0 = 0.45, ρ = 0.4: power 0.90; q0 = 0.60, ρ = 0.4: 0.82; q0 = 0.45, ρ = 0.8: 0.93.
  - Required formal sessions: **1152**; TEXT-only calibration sessions: **192**.
- At the more plausible δ = 0.10 (≈ Gamma 2), power stays far below 0.8 across the whole grid (e.g., J = 24, R = 6: 0.13; even J = 48 cells remain below threshold).
- At δ = 0.20, power with J = 24–32 is 0.28–0.76 depending on q0/ρ; 0.8 is reached only near the top of the grid.
- Type-I error under δ = 0 is approximately calibrated (most cells 0.03–0.07; small-J cells noisier).
- Robustness: power falls with increasing baseline difficulty (q0 = 0.75 ceiling compression) and with smaller J; ρ (0.4 vs 0.8) matters less than J and δ.

## Session accounting (for the feasible 0.8 cells)

- Formal: 48 problems × 2 variants × 2 arms × 6 replicates = 1152 sessions (≈71M tokens at E5-scale cost).
- Calibration (TEXT-only, excluded from estimand): 48 × 2 variants × 2 reps = 192 sessions.

## Interpretation

The interaction estimand Gamma is identifiable in principle (type-I calibrated; median estimated Gamma tracks the target when power is adequate), but at plausible interaction magnitudes the study is **underpowered unless the coordination contrast is engineered to δ ≥ 0.20 on the task-score scale and the problem pool reaches ~48 matched pairs with 6 replicates**. A main-effect power calculation was not used as a substitute.

## Requirements to revisit before a new study

- Engineer LOW→HIGH coordination contrast to δ ≥ 0.20 (or demonstrate it in TEXT-only calibration);
- maintain TEXT-LOW calibration around 0.45–0.60;
- target ≥ 48 matched problems;
- prefer R = 6 over R = 3;
- retain the matched-pair design (same problem for LOW/HIGH) to avoid independent-set variance inflation.
