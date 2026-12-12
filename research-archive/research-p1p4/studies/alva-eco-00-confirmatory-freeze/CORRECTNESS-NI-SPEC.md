# Correctness non-inferiority specification

Correctness is a harm guardrail, not a superiority endpoint.

For paired final correctness:

`Delta_C = P(FINAL_CORRECT_S1) - P(FINAL_CORRECT_S0)`.

Freeze absolute margin `M_C = -0.05`:

- `H0_NI: Delta_C <= -0.05`
- `H1_NI: Delta_C > -0.05`

The 7.5-point candidate is rejected. A 7.5-point absolute degradation can be a large proportional loss when baseline correctness is modest. Five points is selected from preservation semantics and deployment harm tolerance, not from EFF-01's +8.33-point direction or sample-size feasibility.

Each pair is classified as both correct, S0-only correct (`harm`), S1-only correct (`benefit`), or both wrong. The frozen one-sided lower confidence bound is conservative for the paired trinomial risk difference:

`lower_97.5%_CP(benefit / N) - upper_97.5%_CP(harm / N)`.

The Bonferroni combination of exact Clopper-Pearson component bounds has simultaneous coverage of at least 95%. Non-inferiority passes only if this lower bound is strictly greater than `-0.05`. Report `BF_TP` and `BP_TF`, but never substitute them for the frozen NI test.

The power grid uses true `Delta_C=0` as the primary noninferior planning scenario, with `+0.05` and `-0.02` sensitivities. EFF-01's direction is not the planning truth.
