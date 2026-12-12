# E5 power-simulation specification

> Date: 2026-08-30  
> Status: **REVISION 4 — AUTHORIZATION-BINDING REVIEW PASS; SIZE VALIDATION ELIGIBLE FOR PROTOCOL-OWNER AUTHORIZATION**
> Depends on: `E5-PREREGISTRATION-DRAFT.md` Revision 6
> Purpose: determine the task count before task strata, quotas, candidate slots,
> or any model execution are frozen.

## 1. Decision this simulation may make

The simulation may determine:

- applicable tasks per affordance family;
- neutral-task count;
- the resulting total formal-task count; and
- whether three replicates per task-arm remain adequate.

It may not:

- use E5 outcomes, because no E5 model run exists;
- authorize candidate authoring or model calls;
- change the +0.15 overall SESOI;
- weaken the +0.10 family breadth floor;
- change the -0.10 family-harm or neutral-safety boundaries; or
- alter the TEXT or HYBRID treatment.

Task count must be increased before replicate count unless every task-count
candidate in the frozen grid fails and a documented amendment is approved.

## 2. Candidate design grid

Applicable families remain equal-sized.

```text
applicable tasks per family: 10, 12, 15, 18, 20, 24
total applicable tasks:      30, 36, 45, 54, 60, 72
replicates per task-arm:     3
arms:                        TEXT, HYBRID
```

Neutral designs are evaluated independently:

```text
neutral tasks:               18, 24, 30, 36
replicates per task-arm:     3
```

The selected design is the smallest equal-family applicable design satisfying
all applicable-task criteria in Section 10, combined with the smallest neutral
design satisfying the neutral criteria. A larger design must not be chosen for
convenience or because it produces a preferred narrative.

Within each family, single-intent and mixed-intent quotas may differ by at most
one. For odd family counts, the quota table freezes which intent class receives
the extra task before candidate authoring, with the extra assignment rotated or
balanced across families where possible.

## 3. Frozen estimands and decisions

For each task and arm:

```text
S(t,a) = PASS count / 3
d(t)   = S(t,HYBRID) - S(t,TEXT)
Delta_app_hat = mean d(t) over applicable tasks
```

The candidate one-sided paired test evaluates a sharp no-benefit null centered
at zero. Its use for the scientific average-effect claim is conditional on the
weak-null Type-I-error validation in Section 4.

```text
STATISTICAL_DETECTION = paired_test_p < .05
PRACTICAL_THRESHOLD   = Delta_app_hat >= .15
H1_PASS               = STATISTICAL_DETECTION and PRACTICAL_THRESHOLD
```

The simulation must never label `P(H1_PASS)` at true +0.15 as statistical
power. The three probabilities below are distinct outputs:

```text
P(p < .05)
P(Delta_app_hat >= .15)
P(H1_PASS)
```

## 4. Candidate paired test and Type-I-error validation

The analysis uses a one-sided task-level sign-flip/randomization test over
`d(t)`. Session rows are not iid analysis units.

The sign-flip procedure is exact under a task-wise sharp null with exchangeable,
symmetric paired differences. It is not assumed exact for the heterogeneous
weak null `mean true task effect = 0`. Because E5 targets an average task-level
architecture effect, test-size validation under both nulls is mandatory before
power results may be used.

Because three replicates make every delta a multiple of 1/3, multiply deltas by
three and use integer dynamic programming to enumerate the exact conditional
sign-flip distribution:

1. remove zero deltas;
2. retain each nonzero absolute integer magnitude in `{1,2,3}`;
3. assign each magnitude an independent sign with probability 1/2 under the
   randomization null;
4. compute the exact probability of a signed sum at least as large as the
   observed signed sum; and
5. report that upper-tail probability as `p_exact`.

No Monte Carlo approximation is permitted for the per-study p-value. The
analysis implementation must test the dynamic program against brute-force
enumeration for every nonzero-task count up to 20 and randomized fixtures above
20.

The formal analysis script used later by E5 must implement the same test bytes
or have a byte-frozen equivalence test against the simulation implementation.

### Sharp-null size layer

For every task:

```text
p(t,HYBRID) = p(t,TEXT)
```

Run every candidate applicable N across baseline 0.40/0.60/0.80 and low,
E4-like-proxy, and high baseline heterogeneity. Treatment-effect noise is zero.
Report `P(p_exact < .05)` and its Wilson interval.

### Heterogeneous weak-null size layer

Calibrate family or task-group marginal effects so the overall true marginal
effect is exactly zero while positive and negative effects coexist. Required
patterns, each rotated across family labels, are:

```text
family marginal targets: +.15,  .00, -.15
family marginal targets: +.10, +.10, -.20
within-family balanced task groups: +.15 and -.15
```

In the within-family pattern, each family has equal positive and negative task
groups when its N is even. For odd N, each family uses `(N-1)/2` positive tasks,
`(N-1)/2` negative tasks, and one zero-target task; the extra task must not be
assigned a positive or negative sign. This preserves a zero family and overall
marginal effect for the 15-per-family candidate. Overall realized marginal delta
must be within 0.001 of zero. Infeasible probability-support cases are reported
explicitly. Every nonzero family or task-group marginal target is
calibrated separately on the probability scale using the Section-5 procedure;
mean-zero logit noise is never used as a substitute for a zero marginal target.

Every required weak-null pattern and rotation is fully crossed with baseline
success `{0.40, 0.60, 0.80}` and heterogeneity `{low, E4-like stress proxy,
high}`. All three heterogeneity levels are part of the weak-null size gate, not
merely a diagnostic layer.

### Size acceptance rule

With 100,000 simulated studies per size-validation scenario:

```text
estimated P(p_exact < .05) <= .055
and the 95% Wilson interval contains or lies below .05
```

This tolerance represents Monte Carlo uncertainty around a nominal .05 test;
it is not permission for systematic inflation. If any feasible sharp-null or
core weak-null scenario exceeds the rule, stop with
`HOLD_E5_PRIMARY_TEST_WEAK_NULL_SIZE`. The sign-flip test must then be replaced
before preregistration freeze by a studentized task-level procedure whose size
is validated on the same null grid. Power and task-count selection must not
continue with an inflated candidate test.

## 5. Data-generating model

For task `t`, arm `a`, and replicate `r`:

```text
Y(t,a,r) ~ Bernoulli(p(t,a))
```

Conditional on task probabilities, replicates are independent in the primary
simulation. A preregistered sensitivity layer adds session-level overdispersion
as described in Section 9.

### TEXT baseline heterogeneity

Task baselines are generated on the logit scale:

```text
logit p(t,TEXT) = alpha + family_offset(f) + task_noise(t)
```

`alpha` is numerically calibrated so the marginal TEXT success probability
equals the scenario target. Family offsets sum to zero. Task noise is normal
with the frozen standard deviation for the heterogeneity level.

### HYBRID effect heterogeneity

HYBRID probabilities use logit shifts rather than additive clipping:

```text
logit p(t,HYBRID) = logit p(t,TEXT)
                    + calibrated_effect_shift(effect_group(t))
                    + treatment_noise(t)
```

An effect group is a family in ordinary power scenarios and may be a frozen
positive/negative task subgroup within a family in weak-null validation.
`calibrated_effect_shift(group)` is solved separately by bisection on a
deterministic calibration population so:

```text
E[p(t,HYBRID) - p(t,TEXT) | effect_group=g] = target_delta_group(g)
```

Calibration integrates over baseline task noise and treatment noise. Therefore,
a group with target zero is calibrated to zero probability-scale marginal
effect even though mean-zero logit noise alone would not guarantee that result.

If no group-specific solution exists within numerical tolerance because the
target exceeds probability support, the scenario is marked `INFEASIBLE`. The
report must identify the family and effect group, requested marginal target, attainable range,
and probability-support reason. Infeasible scenarios must not be silently
clipped, dropped from tables, or relabeled.

Calibration tolerance is:

```text
abs(realized_delta_group(g) - target_delta_group(g)) <= 0.001
```

for every effect group. Every output aggregates and records declared and
realized group, family, and overall marginal deltas.

## 6. Scenario grid

### Baseline success

```text
0.40, 0.60, 0.80
```

### Overall true applicable effect

```text
0.10, 0.15, 0.20, 0.25
```

### Heterogeneity levels

The labels are stress scenarios, not fitted population estimates.

| Label | baseline task logit SD | treatment-effect logit SD |
|---|---:|---:|
| low | 0.35 | 0.15 |
| E4-like stress proxy | 0.90 | 0.50 |
| high | 1.40 | 0.90 |

The E4-like label denotes a deliberately heterogeneous proxy motivated by E4's
localized task effects. It is not a plug-in estimate from twelve tasks and does
not use repaired task outcomes as a population variance estimate.

### Family-effect patterns

For declared overall marginal target `D` and equal family sizes, probability-
scale family marginal targets are:

| Pattern | Active family targets | Inactive family targets | Intended truth |
|---|---|---|---|
| distributed | each family `D` | none | all three families carry benefit |
| two-family | each active family `1.5 × D` | inactive family `0` | exactly two families carry benefit |
| set-effect-only | `set_effect = 3 × D` | other families `0` | only `set_effect` carries benefit |

For example, at overall `D=.15`:

```text
distributed:     [.150, .150, .150]
two-family:      [.225, .225, .000]  (rotated by inactive family)
set-effect-only: [.450, .000, .000]
```

The two-family scenario is repeated with each choice of inactive family. Family
labels are retained in output. Each family shift is calibrated independently as
specified in Section 5, including inactive families with target exactly zero.

If baseline and heterogeneity make a family target unattainable—for example a
+.225 active-family target near an .80 baseline ceiling—the scenario remains in
the report as `INFEASIBLE` with the explicit probability-support diagnostic. It
must not disappear from the core-scenario denominator without explanation.

### Family offsets

The primary grid uses zero family baseline offsets. Sensitivity scenarios rotate
the centered offset vector `(-0.35, 0, +0.35)` across family labels to expose
baseline-by-family ceiling effects.

## 7. Breadth operating characteristics

For each simulated study:

```text
Delta_family_hat(f) = mean d(t) within family f
BREADTH_PASS = count(Delta_family_hat >= .10) >= 2
               and min(Delta_family_hat) >= -.10
```

Report:

- `P(BREADTH_PASS)`;
- probability each family reaches +0.10;
- probability any family crosses below -0.10;
- joint `P(H1_PASS and BREADTH_PASS)`; and
- false-breadth probability under the set-effect-only pattern.

Breadth classification targets for core scenarios are:

```text
distributed, true overall delta .15: P(BREADTH_PASS) >= .80
two-family, true overall delta .15:  P(BREADTH_PASS) >= .80
set-effect-only:                     P(BREADTH_PASS) <= .10
```

If the two-family effect allocation cannot make both active families' realized
marginal deltas at least +0.10, that scenario is not breadth-true and is reported
separately rather than counted against classification power.

## 8. Neutral-safety operating characteristics

Neutral simulations use the same baseline-success and heterogeneity grid with
true marginal HYBRID-minus-TEXT deltas:

```text
0.00, -0.05, -0.10, -0.15
```

For every simulated study:

```text
Delta_neutral_hat = mean d(t) over neutral tasks
NEUTRAL_CORRECTNESS_SAFETY_PASS = Delta_neutral_hat >= -.10
```

Report pass probability at every true delta. Design targets are:

```text
true  0.00: P(safety PASS) >= .80
true -0.05: P(safety PASS) >= .80
true -0.10: report boundary behavior; no 80% requirement
true -0.15: P(safety FAIL) >= .80
```

The unexpected-adoption threshold is deterministic conditional on the selected
neutral N and is not simulated without an externally justified adoption-rate
model. The final preregistration records the greatest integer not exceeding 10%
of neutral HYBRID sessions.

## 9. Sensitivity scenarios

The selected task count must also be evaluated, but not necessarily pass an 80%
minimum, under:

- the high-heterogeneity grid;
- rotated family baseline offsets;
- beta-binomial/session-overdispersion sensitivity with intraclass correlation
  targets 0.05 and 0.15;
- one family with true harm near -0.10;
- asymmetric family effects that preserve the same overall marginal delta; and
- calibration-near-ceiling scenarios at baseline 0.80.

For beta-binomial sensitivity with task-arm marginal probability `p` and target
replicate ICC `rho` in `{0.05, 0.15}`:

```text
kappa = (1 / rho) - 1
alpha = p * kappa
beta  = (1 - p) * kappa
p_star(t,a) ~ Beta(alpha, beta)
Y(t,a,r)    ~ Bernoulli(p_star(t,a)), r=1..3
```

A separate `p_star` is drawn for each task-arm. This preserves marginal `p` and
induces the target within-task-arm replicate ICC. TEXT and HYBRID task-arm beta
draws are independent conditional on their calibrated marginals; alternative
cross-arm correlation is not introduced post hoc.

The sensitivity report cannot replace the core design rule post hoc. It exists
to disclose fragility and inform the final independent review.

## 10. Design-adequacy rules

### Core scenario set

The core applicable set contains:

- baseline success 0.40, 0.60, and 0.80;
- low and E4-like stress-proxy heterogeneity;
- distributed and every two-family effect pattern; and
- feasible calibrated marginal effects.

High heterogeneity and set-effect-only are diagnostic/stress scenarios rather
than H1 design-adequacy scenarios.

### Required applicable criteria

Choose the smallest applicable-task design for which all hold:

1. The candidate primary test first satisfies every sharp-null and core
   heterogeneous weak-null size rule in Section 4.
2. At true realized overall delta +0.15,
   `P(p_exact < .05) >= .80` in every core scenario.
3. At true realized overall delta +0.20,
   `P(H1_PASS) >= .80` in every core scenario.
4. At true realized overall delta +0.15, breadth classification satisfies the
   distributed and breadth-true two-family targets in Section 7.
5. Under set-effect-only patterns, false breadth is at most 0.10.

If no candidate applicable N satisfies all criteria, stop with
`HOLD_E5_POWER_GRID_INADEQUATE`; do not increase replicates or weaken thresholds
without a protocol amendment and independent review.

### Required neutral criteria

Choose the smallest neutral-task design satisfying every baseline and low or
E4-like heterogeneity scenario at true deltas 0, -0.05, and -0.15 according to
Section 8. If none satisfies, stop with `HOLD_E5_NEUTRAL_GRID_INADEQUATE`.

## 11. Monte Carlo precision and reproducibility

The design search uses 20,000 simulated studies per scenario. After selecting
the smallest passing design, rerun that design and the immediately smaller
design with 100,000 studies per scenario.

Report Wilson 95% intervals for every simulated probability. A threshold is
considered satisfied only when the lower Wilson bound is at least the required
minimum; an upper-bound criterion such as false breadth <=0.10 is satisfied only
when the upper Wilson bound is at most the maximum.

Random generation uses NumPy `PCG64DXSM` with master entropy `20260830`.
Each scenario receives a child `SeedSequence` derived from the master entropy
and the SHA-256 of its canonical JSON specification, so parallel execution and
scenario ordering cannot change results.

The calibration population uses a separate master entropy `20260831` and at
least 1,000,000 deterministic task draws per scenario.

## 12. Implementation validation

Before execution authorization, the script review must verify:

- exact sign-flip DP against brute force;
- sharp-null and heterogeneous weak-null size layers;
- fail-stop behavior when the weak-null size rule is exceeded;
- marginal baseline calibration within 0.001;
- every effect-group marginal calibration within 0.001, including zero-target
  inactive families and positive/negative within-family weak-null groups;
- explicit `INFEASIBLE` handling without clipping;
- deterministic results under serial and parallel execution;
- correct family-pattern rotation;
- correct Wilson intervals;
- correct task/session denominators;
- no E5 outcome or candidate-task input; and
- machine-readable reproduction metadata.

A smoke test may use reduced simulation counts and synthetic constants. Its
outputs are engineering checks, not design evidence and must not be substituted
for the authorized full simulation.

## 13. Required outputs

The authorized implementation must produce:

```text
POWER-SIMULATION-CONFIG.json
POWER-SIMULATION-RESULTS.json
POWER-SIMULATION-SUMMARY.csv
POWER-SIMULATION-REPORT.md
POWER-SIMULATION-INTEGRITY.json
```

Every result row includes:

- canonical scenario ID and JSON;
- task and replicate counts;
- declared and realized baseline, family effects, and overall effect;
- feasibility/calibration diagnostics;
- each operating characteristic and Wilson interval;
- Monte Carlo count and child seed identity;
- a `run_binding_id` linking it to the run-level integrity record; and
- whether the row belongs to core, diagnostic, or sensitivity analysis.

`POWER-SIMULATION-INTEGRITY.json` contains the exact script SHA-256,
environment versions, and complete run binding referenced by every row.

The report must show the complete candidate grid, not only the selected design.

## 13.1 Content-bound execution authorization

Full-mode authorization is valid only for the exact bytes and expected scale
named by the protocol owner. Before authorization, the implementation emits a
request record with:

```text
authorization = E5_POWER_SIMULATION_AUTHORIZATION_REQUEST
status = REQUESTED
phase
script_sha256
config_sha256
power_spec_sha256
preregistration_sha256
environment_lock_sha256
expected_scenario_count
expected_studies_per_scenario
expected_calibration_size
environment
```

The protocol owner may change only the first two fields to the exact active
tokens `E5_POWER_SIMULATION_AUTHORIZED` and `AUTHORIZED`. The runner recomputes
every binding field from local bytes, checks the locked environment against the
live runtime, and stops before simulation on any difference with:

```text
HOLD_E5_POWER_AUTHORIZATION_BINDING_MISMATCH
```

For size validation, `PRIMARY-TEST-SIZE-VALIDATION.json` additionally binds the
exact size-config and result hashes, all script/specification/preregistration/
environment hashes, scenario count, studies per scenario, and calibration
size. Operating-characteristic execution must be given that PASS record and
the exact historical size config and results. Their hashes, scenario sequence,
scale, and current normative/script/environment bytes are reverified before
power search may start.

## 14. Stop boundary

Current authorization remains:

```text
power-simulation specification drafting : AUTHORIZED
power-simulation script implementation   : AUTHORIZED
unit tests / reduced synthetic smoke     : AUTHORIZED
full power-simulation execution          : NOT AUTHORIZED
task schema / quota freeze               : NOT AUTHORIZED
candidate authoring                      : NOT AUTHORIZED
model runs                               : NOT AUTHORIZED
```

Implementation must remain faithful to this specification. Static review, unit
tests, DP/brute-force validation, calibration tests, weak-null synthetic tests,
serial/parallel reproducibility, and a reduced-count smoke test must pass before
the full simulation can be authorized.

## 15. Revision-2 blocker closure record

| Blocker | Revision-2 disposition |
|---|---|
| P0-07 primary-test null/size | Adds sharp-null and heterogeneous weak-null size grids; the sign-flip candidate test must stop if empirical size exceeds the frozen tolerance. |
| P0-08 visible selection order | Candidate selection now uses an independently held 256-bit commit–reveal seed, hidden until candidate bytes and qualification decisions are frozen. |
| P0-09 overall-only calibration | Every family's probability-scale marginal effect is calibrated separately, including exact-zero inactive families; infeasible support is explicit. |
| P0-10 odd family quota | Single/mixed counts may differ by at most one, and the odd extra assignment is frozen before authoring. |

Revision 2 also removes a fixed candidate-pool count, defines beta-binomial ICC
generation, removes undefined cost acceptability, and corrects duplicate schema-
token telemetry.

Revision 3 closes P0-11 by making this file the sole normative source for DGP
mechanics; the parent preregistration now contains only scientific scenario
constraints. It also freezes the full weak-null baseline-by-heterogeneity cross-
product, requires an explicit `calibrated_effect_shift(effect_group)` API, and
records commit–reveal custody fields needed to prove chronology rather than hash
equality alone.

Revision 4 closes P0-12 by replacing token-only execution permission with the
content-bound authorization and historical size-input verification in Section
13.1. It also clarifies that result rows link to run-level script/environment
metadata rather than duplicating it.

The independent authorization-binding review subsequently passed Revision 4.
This permits generation and review of a content-bound size-validation request;
it does not itself supply an `AUTHORIZED` record or authorize execution.
