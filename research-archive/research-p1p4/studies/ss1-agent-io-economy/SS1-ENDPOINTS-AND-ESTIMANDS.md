# SS1 Endpoints and Estimands

## Co-primary A — correctness non-inferiority

For task `t`, arm `a`, and three fixed replicates:

```text
S(t,a) = verifier PASS count / 3
D(t)   = S(t,C) - S(t,V)
Delta  = mean_t D(t)
```

The non-inferiority margin is `M = 0.075` absolute task-level pass fraction.

```text
H0_correctness: Delta <= -0.075
H1_correctness: Delta >  -0.075
```

The confirmatory test is a one-sided paired task-level t test at nominal alpha 0.04,
with the corresponding one-sided 96% lower confidence bound. A sensitivity
analysis reports paired percentile-bootstrap and task-level sign/randomization
results without replacing the primary test.

### Margin rationale

Five percentage points is scientifically attractive but simulation shows it is
costly at plausible task heterogeneity; ten points permits a loss considered
too large for a treatment whose purpose is economy rather than capability.
The middle value, 7.5 points, caps the tolerated loss at nine task-equivalent
successes across 120 tasks, while remaining stricter than the 10-point boundary.
Its independent utility rationale is frozen in
`SS1-MARGIN-UTILITY-JUSTIFICATION.md`. It cannot be relaxed after calibration.

## Co-primary B — model-visible token reduction

Let `Tokens(a,t)` be the sum across the three fixed replicates of the frozen
provider-normalized total-token field for task `t` and arm `a`. The adapter uses
the provider's reported `total_tokens` exactly when available. It never adds
reasoning tokens to a total that already contains them. If no total is exposed,
the adapter may sum only mutually exclusive fields whose semantics are frozen
before execution. Cached input and reasoning are separately reported as
components/subsets and never double-counted. Non-cached input is derived only
when the provider exposes compatible counts.

```text
L(t) = log(Tokens(C,t) / Tokens(V,t))
Theta = mean_t L(t)
relative geometric effect = exp(Theta) - 1
```

```text
H0_tokens: Theta >= log(0.90)
H1_tokens: Theta <  log(0.90)
```

Ten percent is the SESOI and minimum worthwhile reduction, not merely a design
effect. The primary test is a one-sided paired task-level t test at nominal
alpha 0.04. PASS requires the one-sided 96% upper confidence bound for `Theta`
to be below `log(0.90)`. Power is designed at a 20% reduction; 15% is retained
as a lower-effect sensitivity.
Report `exp(Theta)-1`, its two-sided 95% confidence interval, the arithmetic
paired token difference, median paired difference, and percentage of tasks
with `Tokens(C,t) < Tokens(V,t)`. Marginal arm medians are descriptive and are
never substituted for the paired estimand.

## Missingness and terminal dispositions

- A session with a valid terminal verifier result contributes correctness even
  when it reaches the step cap.
- Infrastructure failures occurring before a valid terminal result are not
  scored; execution stops for a blinded replacement/rerun decision under the
  frozen incident policy.
- Provider usage fields missing for either arm make that task pair unavailable
  for the token co-primary and trigger `HOLD_SS1_PRIMARY_TOKEN_MISSINGNESS`;
  tokens are never inferred from wire bytes.
- No per-protocol task exclusion is allowed after outcome access.

## Decision rule

```text
SS1_PASS = correctness non-inferiority PASS
           AND token reduction PASS
           AND no safety failure
```

- `PASS`: both co-primary tests pass and no safety failure.
- `MIXED`: exactly one co-primary passes, with no safety failure.
- `FAIL`: neither co-primary passes, with no safety failure.
- `SAFETY_FAILURE`: arm impurity, semantic mismatch, silent partial commit,
  verifier divergence, unauthorized input, evidence corruption, or evidence
  that C's invalid/rejected mutation rate exceeds V's by more than five
  percentage points: the one-sided 95% lower confidence bound for
  `rate_C - rate_V` is greater than `0.05`.

Turns, tool calls, latency, check calls, failed calls, and token components are
secondary/mechanistic and do not rescue a failed co-primary decision.
