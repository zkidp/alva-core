# Primary efficiency estimand

Primary endpoint: `MODEL_MEDIATED_MECHANICAL_EDIT_REQUEST_COUNT`.

For task pair `i`:

- `M0_i`: count in `STRONG_TEXT_BASELINE`.
- `M1_i`: count in `CONSTRAINED_MECHANICAL_OFFLOAD`.
- `D_i = M0_i - M1_i`; positive favors offload.
- `Delta_M = mean(D_i)` over all scientifically valid scheduled pairs under the frozen missingness rule.

A generation request counts once when at least one dispatched accepted mutation in that provider turn changes the pre-frozen mechanically required signature/caller propagation obligation set. Multiple qualifying mutations in one turn still count once. A mixed request counts for the primary endpoint when its mechanical predicate is true. Discovery, pure semantic-value editing, verification, recovery without an accepted mechanical mutation, and unrelated editing do not count.

Scientific minimum effect: `delta_M = 1.0` request/task. Avoiding one complete model-mediated mechanical edit round is independently interpretable and was selected prospectively, not from EFF-01's mean.

Hypothesis at one-sided alpha 0.05:

- `H0: Delta_M <= 1.0`
- `H1: Delta_M > 1.0`

The task pair is the independent unit. The primary statistic is the paired mean difference. The frozen inferential method is the simulation-calibrated studentized paired-mean procedure in `PRIMARY-ANALYSIS-VALIDATION.json`: reject only when the studentized statistic exceeds `2.3263478740408408`, equivalently when the calibrated lower bound exceeds 1.0. This critical value provides at least 95% coverage over the frozen nuisance grid; it is intentionally more conservative than the nominal Student-t critical value that failed the skew validation.
