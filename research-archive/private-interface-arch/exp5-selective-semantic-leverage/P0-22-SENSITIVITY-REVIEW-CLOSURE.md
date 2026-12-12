# P0-22 sensitivity review closure

> Date: 2026-08-31
> Protocol-owner review source: `a0a308b2573cdc057fa8f3daac418c5782b171f3`
> Sensitivity results Git blob: `2ed665072877d1b20e52aa97bb0dd7669781762e`
> Sensitivity integrity Git blob: `5106039a6b5671b147f09ac632f11ae80712254f`
> Disposition: **EXECUTION ACCEPTED; POWER/DESIGN PHASE CLOSED**

## 1. Execution review

The authorized P0-22 sensitivity run is accepted as valid evidence:

```text
phase                    = sensitivity
scenario_count           = 216
all_terminal             = true
engineering_only         = false
config_sha256            = ca7b93c257675b15b5e99308f0caa9022e419201aa5e923db9b587ed45c19a4b
expected studies/scenario= 20000
calibration              = 1000000
selected applicable N    = 120
selected neutral N       = 48
```

Observed status counts are retained as reported:

```text
OK         = 138
INFEASIBLE = 78
TOTAL      = 216
```

Sensitivity is descriptive stress evidence. It does not re-select N and does
not replace the frozen core design rule.

## 2. Protocol-owner interpretation correction

The raw sensitivity outputs are valid, but two interpretations in
`SENSITIVITY-AM01-RESULT-SUMMARY.md` must not be carried forward unchanged.
This closure record supersedes those interpretations while preserving the
historical summary file.

### 2.1 High-heterogeneity applicable and neutral rows must be separated

The `high-het` layer contains both 60 applicable scenarios and 12 neutral
scenarios. Therefore the reported `detection 0.000-1.000` and `H1 0.000-1.000`
range across all 72 rows is not an applicable-task robustness statistic: neutral
zero/negative-effect rows naturally contribute near-zero H1 values.

Future reporting must summarize high-heterogeneity applicable rows separately
from neutral rows. Neutral sensitivity must use the neutral-safety metrics,
not H1, as its primary descriptive quantity.

### 2.2 H1 near 0.5 at true overall +0.15 is boundary behavior

For the harm and asymmetric layers, the true overall applicable effect is
exactly `+0.15`, which is also the frozen practical threshold in `H1_PASS`.
Detection is approximately 0.99-1.00 in the feasible rows, while
`P(Delta_app_hat >= .15)` is approximately one half. Consequently H1 near
0.51-0.52 is expected threshold-boundary behavior; it is not evidence that the
paired test lost detection power.

The asymmetric `(+.05,+.20,+.20)` family does not have a family-level
`+.15` H1 requirement. The `+.05` family therefore does not explain H1 through
failure to meet a family practical threshold. The relevant family-level
sensitivity statistic is breadth, which remains high in the observed asymmetric
rows.

For the one-family-harm layer, breadth near 0.52 is also interpretable as a
boundary phenomenon: the harmed family is calibrated exactly at the frozen
minimum-family boundary `-0.10`, so roughly half of finite-sample estimates lie
on either side of that boundary while the other two families are strongly
positive. This is useful fragility information, but should be described as
boundary sensitivity rather than as a failure of the core design.

## 3. Robustness conclusion

The sensitivity evidence does not create a protocol reason to reopen the
frozen sample-size decision.

- Rotated-offset feasible scenarios retain very high detection and strong
  breadth; their lower H1 values occur at the +0.15 practical boundary.
- ICC 0.05/0.15 scenarios remain feasible and retain high detection and breadth,
  indicating that moderate within-task-arm overdispersion does not collapse the
  selected design.
- Asymmetric family effects retain high detection and strong breadth despite one
  family carrying only +0.05 true effect.
- One-family harm exposes the intended `-0.10` family-harm boundary: detection
  remains high, while the breadth decision is sensitive at that exact boundary.
- Baseline-0.80 ceiling scenarios contain many structural probability-support
  `INFEASIBLE` rows. These are DGP support limitations, not failed model
  executions, and remain disclosed rather than clipped.
- High-heterogeneity results require split reporting by task kind; neutral rows
  should be described with neutral-safety metrics.

No sensitivity result changes the authoritative task counts.

## 4. Final power/design freeze

```text
applicable tasks                 = 120
  set_effect                     = 40
  rename_entity                  = 40
  migrate_signature              = 40
neutral tasks                    = 48
formal tasks total               = 168
arms                             = 2
replicates per task-arm          = 3
formal model sessions            = 1008
```

The core sample-size selection, Amendment-01 confirmation, and P0-22
sensitivity evaluation are now closed. No further power simulation is required
before task construction unless a future protocol amendment explicitly reopens
this phase.

## 5. Next authorized phase

**Task-construction governance preparation is AUTHORIZED.**

The next work may freeze the Author A / Author B / Reviewer C role assignments,
independence attestations, task-slot/quota table, reserve/replacement rules,
commit-reveal/randomization procedure, concordance artifacts, and G1-G8 review
workflow for the 168 fresh tasks.

Actual E5 model calls remain **NOT AUTHORIZED**.

Candidate task content should not be treated as formally admitted to E5 until
the construction-governance packet and deterministic admission/replacement
rules are frozen. Sensitivity results must not be used as task-specific
construction input.
