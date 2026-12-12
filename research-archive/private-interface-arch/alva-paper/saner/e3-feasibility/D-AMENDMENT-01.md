# D-AMENDMENT-01 (2026-08-27): retain the full 24-task qualified pool

## Statement

**No E3 model outcome has been observed at the time of this amendment.**
Zero formal model runs have executed; no trajectory, churn score, or
correctness result from the E3 task suite exists. This amendment is a pure
design decision made during independent review of D4's covariate balance.

## Change

```text
BEFORE (D v1): 16 tasks (8 matched + 8 neutral) x 2 arms x 2 reps = 64 runs
AFTER  (D v1.1): 24 tasks (12 matched + 12 neutral) x 2 arms x 2 reps
                 = 96 formal runs
```

Reason (frozen):

1. D4's objective minimized mean standardized imbalance but allowed a
   single covariate (touched_functions) to reach |z| = 0.92;
2. all 24 candidates are fully qualified (50 wrong variants rejected,
   no-unrelated-changes gate enforced, C1 hash-frozen), so retaining them
   avoids an unnecessary, reviewer-attackable exclusion;
3. A1 gains 8 -> 12 matched tasks; A2 gains 16 -> 24 task units;
4. no reviewer can ask "why these 16 of 24?".

## Unchanged (frozen)

SESOI definition (as re-locked in v2.4), endpoints, churn classifier,
window definition, intervention (parameter-addition signature migration),
task contents, verifiers, qualification records. Only the task count and
the estimator uniqueness change.

## Statistics after the amendment

```text
A1: 12 matched tasks; exact sign-flip permutation 2^12 = 4096
A2: 12 matched vs 12 neutral; exhaustive task-label permutation
    C(24,12) = 2,704,156 assignments
B:  task-level paired reach-rate deltas over 24 tasks
```

## Governance

- D-ANALYSIS-PLAN.md is updated to v1.1 (96 runs; mean-only SESOI/estimator;
  zero-window task-arm rule; B task-level paired).
- experiment3-preregistration.md is updated to v2.4.
- d4_select_tasks.py remains as the executed record of the superseded
  16-task selection; it is NOT used for the final suite.
