# E3 analysis plan -- D (frozen before any sensitivity output)

Status: **v1.1 (2026-08-27), amended by D-AMENDMENT-01.** D1 was frozen
BEFORE reading any historical trajectory numbers. D2-D4 may only execute
the rules below; the rules cannot be revised because of what the numbers
look like. D-AMENDMENT-01 retains the FULL 24-task pool (96 runs) and locks
the mean as the primary estimator.

## D1. SESOI (practically meaningful effect) -- frozen

For the churn estimand on a task, define the paired task effect as
`HIGH - LOW` (positive = HIGH has MORE churn; negative = HIGH has less).

```text
PRACTICALLY MEANINGFUL = BOTH (MEAN-based; v2.4/v1.1):
  (1) mean LOW matched churn - mean HIGH matched churn >= 1 call, AND
  (2) (mean LOW - mean HIGH) / mean LOW >= 25%
```

The MEAN task-level paired difference is the primary estimator for A1, A2,
and SESOI; the median paired difference is a robust descriptive summary
only. No post-hoc mean/median choice. Rationale (frozen): churn is a
count; low-baseline tasks make percentage unstable, so an absolute floor
of 1 call is required. 25% is chosen over 20% and 30%.

## D1b. Estimand hierarchy -- frozen

```text
Primary A1 (mechanism presence):
  task-level paired HIGH-LOW churn on MATCHED tasks (12)
  estimator: MEAN paired difference (median = descriptive only)
  test: exact sign-flip permutation (2^12 = 4096), two-sided

Primary A2 (mechanism specificity -- the key result):
  per-task delta = HIGH churn - LOW churn (task mean)
  A2 = mean(delta on matched) - mean(delta on neutral)
  test: EXHAUSTIVE task-label permutation under the prespecified
        exchangeability assumption over 24 tasks (assign 12 of 24 as
        "matched"; C(24,12) = 2,704,156). NOT randomization inference;
        inferential scope = specificity within this task set

Guardrail B (task-level paired is primary):
  reach_rate per task-arm in {0, 0.5, 1}
  B_delta(task) = reach_rate_HIGH - reach_rate_LOW
  report mean/median task-level B_delta + paired interval/test
  run-level Clopper-Pearson = descriptive only (runs nested in tasks)

Secondary:
  neutral-arm paired contrast (descriptive, not a headline test)
  total protocol calls; mutation-call count; tokens; wall time;
  hidden-verifier correctness; failure taxonomy
```

## Zero-window task-arm rule (v1.1)

Task-level conditional churn delta defined ONLY when both arms have >= 1
window-reaching run. No imputation, no replacement run, no post-hoc task
substitution. A1/A2 report prespecified count, evaluable count, and exact
IDs of non-evaluable tasks. If one arm systematically lacks windows,
Guardrail B governs interpretation; the successful subset alone cannot
support a churn claim.

Interpretation rule (frozen): "HIGH reduces churn" is NOT claimed from A1
alone. The granularity-specific claim requires A2 (matched delta clearly
below neutral delta) with Guardrail B comparable across arms; A1 without
A2 is reported as a matched-task effect only.

## D1c. Design size -- frozen

```text
24 tasks (12 matched + 12 neutral) x 2 arms x 2 repetitions = 96 formal runs
```

Task-level analysis; repetitions within task/arm aggregated. The full
24-task pool is retained per D-AMENDMENT-01 (no subset selection).

## D2. Historical data usage -- frozen

The frozen churn classifier (CHURN-CLASSIFIER.md v1) is the ONLY scoring
rule. Historical 176-run summaries and the t04/t07 trajectory archive are
used EXCLUSIVELY for:

```text
- dispersion / variance planning (between-task, within-task)
- check-PASS reachability rates (Guardrail B prior)
- distribution shape and zero-inflation checks
```

PROHIBITED on historical data:

```text
- re-selecting or re-weighting the hypothesis
- modifying CHURN-CLASSIFIER.md or the window definition
- choosing endpoints or tasks because effects look favorable
- changing SESOI after seeing estimates
```

Data limitation (frozen, disclosed): the anonymous artifact holds per-call
trajectories only for t04/t07 (case-study archive). For t04/t07 the frozen
classifier's window/categories are applied to the derived per-call
categories as a labeled PROXY (exact per-call `ok`/revision data lives in
the withheld raw transcripts). For the other six tasks the summaries offer
aggregate proxies (tool_calls, protocol_errors, fix_rounds,
first_check_ok) which are reported as dispersion/robustness context, NOT
as churn scores. The formal runner will record per-call sequences so the
frozen classifier applies exactly.

Outputs required:

```text
per task: n valid trajectories; P(reaches check PASS); conditional churn
          median/mean; IQR/SD
across tasks: between-task variance; within-task variance; distribution
          shape (zero-inflation, skew)
tasks WITHOUT a window: reported in full (never silently dropped)
```

## D4. Final task selection -- SUPERSEDED by D-AMENDMENT-01

The 8+8 selection rule (d4_select_tasks.py, objective = mean |zM-zN|,
diversity constraints, lexicographic tie-break) was executed and recorded,
but is SUPERSEDED: D-AMENDMENT-01 retains all 24 qualified tasks because
(a) the 8+8 objective allowed a single-covariate imbalance
(touched_functions |z| = 0.92), (b) all 24 are qualified and C1-hash-frozen,
and (c) retaining them removes an unnecessary exclusion question. The final
suite is ALL 24 tasks; no selection is needed.

## Gate

D2-D4 may proceed only after this plan is committed. Final preregistration
freeze requires: SESOI (frozen here), n (frozen here), A1/A2/B (frozen
here), task IDs (from D4), and the C1 freeze manifest.
