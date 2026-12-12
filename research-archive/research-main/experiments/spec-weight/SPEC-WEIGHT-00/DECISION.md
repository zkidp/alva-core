# SPEC-WEIGHT-00 — Mechanical Decision (Session C2)

> Date: 2026-08-22. This decision is produced mechanically from the frozen
> `GATE-FACTS.json` (Session B, clean rerun). Rule: **ALL GATES PASS -> GO;
> ANY GATE FAIL -> HOLD.** No researcher discretion is applied.

## Gate facts (frozen, thresholds unchanged)

| gate | threshold (frozen) | observed | passes |
|---|---|---|---|
| Gate 1 — recurrence | >= 3 independent historical tasks with pre-existing declared specification contradicting implementation that the checker does not reject | 0 (all 5 frozen G6a–G6d sites have no pre-existing contract) | **false** |
| Gate 2 — compiler-owned information | all detection facts from existing contract + program/path facts + compiler-known types/constants | compiler_known_only = no for all 5 cases (facts live in hidden verifier / task-spec prose) | **false** |
| Gate 3 — pre-existing specification | every counted contract predates the failure | 0 counted cases; corpus has 0 pre/post/inv clauses | **false** |
| Gate 4 — density/authoring ceiling | >= 8 independently authorable target tasks whose base programs already contain relevant contracts | ELIGIBLE_INDEPENDENT_TARGET_SEEDS = 0; HISTORICAL_CORPUS 0/322 contracted | **false** |

## Decision

```text
SPEC-WEIGHT-00 = HOLD
```

## Predeclared HOLD conclusions (protocol, unchanged)

```text
contract-addressable residuals < threshold:
  residual semantic failures are not sufficiently addressable by existing
  declared contracts.

contract density is low:
  the limiting factor is specification availability, not specification
  checking.
  future research question: can agents be induced to produce useful
  specifications?
  compiler modification: NONE.
```

## Joint interpretation (Session C3)

```text
HISTORICAL MIGRATION HYPOTHESIS = NOT_SUPPORTED
SPEC-WEIGHT-00 = HOLD
=> quadrant 4: the line's joint hypothesis stops.
```

Implications:

- No static contract discharge is implemented. Compiler modification: NONE.
- The blind recoding did not observe a shift of the dominant residual class
  (G6G7 family was dominant in both stages); it observed a reduction in
  failure rate with a compositionally similar residual profile.
- The predeclared HOLD conclusion stands: the bottleneck in this evidence is
  specification availability, not specification checking.
- Future research question (per frozen protocol): can agents/programs be
  induced to declare sufficiently strong, relevant specifications?
