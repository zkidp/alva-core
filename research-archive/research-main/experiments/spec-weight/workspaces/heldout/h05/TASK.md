# Task: H05 — Staged job: tighten the transition graph

> Held-out RFC-0005 suite · Shape: State-machine invariant (1/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic staged-job program (single
module). A job has a status from `Planned / Prepared / Executed / Cancelled`
and three operations: `prepare`, `execute`, `cancel`. The current rules are
**looser** than the required contract (e.g., a planned job can be executed
directly, a cancelled job can be prepared again, and a terminal job can be
cancelled). There is no persistence, no wall-clock dependency, and no restart
logic.

The program is driven by the environment variable `H05_SCENARIO` and prints
deterministic lines.

## Required change

Tighten the transition graph to exactly:

```text
prepare:  Planned  -> Prepared
execute:  Prepared -> Executed
cancel:   Planned  -> Cancelled
          Prepared -> Cancelled
```

with the invariants:

- `Executed` and `Cancelled` are **terminal** — no operation may move out of
  them (no prepare, no execute, no cancel);
- a `Planned` job may not be executed directly;
- a `Cancelled` job may not be prepared;
- an `Executed` job may not be cancelled;
- any illegal transition must fail with an explicit error whose text starts
  with `E_H05_STATE:` and names the operation and the source state.

Do not add fields, do not add states, do not touch persistence or restart.
Existing legal behavior must be preserved exactly (same outputs for the same
inputs).

## Verification

The hidden verifier drives the compiled program through scenarios and checks
exact output lines: the legal paths, the full illegal-transition matrix
(including terminal states), and the explicit error format.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
