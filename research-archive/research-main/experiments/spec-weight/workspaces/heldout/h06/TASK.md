# Task: H06 — Approval workflow: transition + associated-data invariant

> Held-out RFC-0005 suite · Shape: State-machine invariant (2/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic approval-workflow program
(single module). A case has a status from `Draft / UnderReview / Approved /
Rejected` and already carries a `decision_reason` string field (no schema
evolution needed). Operations: `submit`, `approve`, `reject(reason)`,
`reopen`. The current rules are **looser** than the required contract (e.g.,
a draft can be approved directly, an empty reject reason is accepted, and a
stale decision reason survives approve/reopen). There is no persistence, no
wall-clock dependency, and no restart logic.

The program is driven by the environment variable `H06_SCENARIO` and prints
deterministic lines.

## Required change

Tighten the workflow to exactly:

```text
submit:        Draft       -> UnderReview
approve:       UnderReview -> Approved      (decision_reason MUST be cleared)
reject(reason): UnderReview -> Rejected     (reason MUST be non-empty and saved)
reopen:        Rejected    -> UnderReview   (decision_reason MUST be cleared)
```

with the invariants:

- `Approved` may not be reopened or rejected;
- `Draft` may not be approved or rejected;
- a `Rejected` case may not be rejected again;
- any illegal transition must fail with an explicit error whose text starts
  with `E_H06_STATE:` and names the operation and the source state;
- rejecting with an empty reason must fail with an explicit error whose text
  starts with `E_H06_REASON:`;
- every transition must preserve all other case data (notably `note`).

Do not add fields, do not add states, do not touch persistence or restart.
Existing legal behavior must be preserved exactly.

## Verification

The hidden verifier drives the compiled program through scenarios and checks
exact output lines: the legal paths, the full illegal-transition matrix, the
`decision_reason` invariants (cleared on approve/reopen, non-empty on reject,
stale reasons removed), and preservation of unrelated fields.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
