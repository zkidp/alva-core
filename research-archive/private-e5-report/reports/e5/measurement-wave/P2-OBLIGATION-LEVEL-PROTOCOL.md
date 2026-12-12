# P2 — set_effect Obligation-Level Scoring Protocol (Frozen)

**Record:** `E5_P2_OBLIGATION_SCORING_PROTOCOL_01`

**Label:** POST-CONFIRMATORY / EXPLORATORY. This protocol is frozen before any obligation-level computation. It does not alter or replace the E5 confirmatory verdict (H1 = FAIL, BREADTH = FAIL, E6 = NOT AUTHORIZED).

## 1. Scientific hypothesis

**Treatment specificity:** any HYBRID-versus-TEXT difference on set_effect tasks should be concentrated on the obligation directly covered by the `set_effect` affordance (OBL-001), not uniformly present on uncovered obligations. The analysis is not merely directional.

## 2. Task population and sensitivity populations

- **Main population:** the 40 formal applicable set_effect tasks, TEXT and HYBRID arms (240 scheduled sessions).
- Sessions are the observation carriers; the task is the statistical unit.
- **C001 handling:** C001's operative verifier was defective (nonexistent ALVA path); its sessions have no parsed predicates and are **unscorable**. C001 is excluded from all obligation-level deltas and reported separately. The remaining scorable task population is therefore 39 tasks unless additional unscorable tasks are found (counted, not imputed).
- Sensitivity populations (each labeled):
  - S1: exclude C001 only (= main scorable population, n = 39 tasks where both arms have ≥1 scorable replicate).
  - S2: exclude the C028–C051 hard-floor tasks (leaves the non-floor set_effect tasks, expected n = 19–20).
  - S3: floor-only tasks (C028–C051) alone.
  - S4: sessions-only (no task aggregation) as a descriptive supplement, never as the primary statistic.

## 3. Mapping from verifier predicates to obligations

Verifier predicate keys encode the obligation number:

- keys containing `p-obl1` → OBL-001;
- keys containing `p-obl2` → OBL-002;
- keys containing `p-obl3` → OBL-003.

## 4. Session-level obligation scoring

For each session and each obligation present in that session's parsed predicates:

- **PASS** if all mapped predicates are true;
- **FAIL** if any mapped predicate is false;
- **MISSING** if no mapped predicate exists for that obligation.

If the entire parsed result is absent or non-JSON (e.g., C001 verifier crash, CHECK-fail sessions with empty `predicates`), all obligations are **UNSCORABLE** for that session.

## 5. Three-replicate task aggregation

For task `t`, arm `a`, obligation `k`:

`f(t,a,k) = (# scored replicates of (t,a) with obligation k PASS) / (# scored replicates of (t,a))`

A replicate is "scored" for obligation `k` when that obligation is PASS or FAIL (not UNSCORABLE). If an arm has zero scored replicates for a task, the task is excluded from that arm's delta for that obligation (reported).

## 6. Missing / no-predicate / VERIFY_CHECK cases

- VERIFY_CHECK-failure sessions (empty predicates, `VERIFY_CHECK fail`): UNSCORABLE, excluded from obligation fractions, counted separately.
- Runtime-error sessions (e.g., C001): UNSCORABLE, counted separately, never imputed as PASS or FAIL.
- No session is inferred or guessed.

## 7. Statistical unit and effect definitions

Statistical unit = task. All deltas are task-unit means.

Let `Delta_k = mean_t [ f(t,HYBRID,k) - f(t,TEXT,k) ]` over tasks scored for obligation `k` in both arms.

For set_effect, the affordance application record serves **OBL-001 only** (covered obligation) on every audited task.

Uncovered obligations:

- single-stratum tasks: OBL-002 (preservation);
- mixed-stratum tasks: OBL-002 (constructor/state-entry) and OBL-003 (preservation).

For each task define:

`u(t) = mean over uncovered obligations k of [ f(t,HYBRID,k) - f(t,TEXT,k) ]`

Then:

`Delta_covered = Delta_OBL001`

`Delta_uncovered = mean_t u(t)`

`Psi = Delta_covered - Delta_uncovered`

`Delta_covered / Delta_full` is **not** used as a primary statistic (potentially unstable when `Delta_full ≈ 0`); `Delta_full` is reported for context only.

## 8. Uncertainty and permutation / sign-flip procedure

- Two-sided exact/randomization sign-flip tests, with the task as the unit.
- For `Delta_OBL001`: independently flip the sign of each task's covered delta with probability 1/2 and recompute the mean; two-sided p = fraction of flips with |mean| ≥ |observed|.
- For `Psi`: flip the sign of the *pair* `(d_covered(t), u(t))` jointly per task (arm-label randomization), recompute `Psi`; two-sided p = fraction of flips with |Psi| ≥ |observed|.
- Deterministic seed `20260904`; 200,000 randomizations when full enumeration is not used. When the number of contributing tasks ≤ 20 and both deltas are symmetric, full enumeration (2^T) is used.
- Missing data are not randomized away; tasks without both-arm scores contribute nothing to the mean and to the test.

## 9. Multiple-obligation aggregation

Obligations are aggregated only through the per-task means described in §5–§7. No session-level composite of obligations is defined. End-to-end verifier PASS/FAIL remains the frozen task-level outcome and is reported separately for context.

## 10. Non-discriminative sessions under binary scoring

Mechanically count:

1. **Session level:** sessions whose end-to-end verifier result is FAIL but whose parsed predicates contain at least one PASS and one FAIL obligation (i.e., carry obligation-level information despite an end-to-end FAIL). Report count and identities.
2. **Task level:** tasks that are non-discriminative under end-to-end binary task scoring (S_TEXT = S_HYBRID) yet have a nonzero obligation-level delta for at least one obligation (i.e., become discriminative under obligation-level scoring). Report count and identities.

This count is computed from evidence; it is not assumed to be 120.

## 11. Bottleneck claim test

Descriptive test of the claim that adopted-but-full-task-failing set_effect HYBRID sessions concentrate on OBL-002:

- Among HYBRID sessions that adopted `set_effect` (≥1 ok call) and failed end-to-end, tabulate the false-obligation pattern (which obligations are FALSE).
- Compare with the TEXT arm's false-obligation distribution (no adoption possible).
- Report absolute OBL-002 PASS fractions in both arms (session level and task level) and the estimate plus uncertainty for the OBL-002 arm comparison. A non-significant comparison is **not** evidence of equality.

## 12. C001 sensitivity

C001 is reported separately (all obligations UNSCORABLE; end-to-end outcomes are verifier artifacts). All main deltas are computed on the scorable population excluding C001; a supplementary row reports the population definition explicitly.

## 13. Report contents

P3 output must include: `Delta_OBL001`, `Delta_OBL002`, `Delta_OBL003`, `Delta_uncovered`, `Psi`, task-level distributions, uncertainty, relevant tests, full-task `Delta` for context only, OBL-002 absolute levels in both arms, non-discriminative-session/task counts and identities, and the C001 sensitivity statement.

All Stage P3 output is labeled POST-CONFIRMATORY / EXPLORATORY.
