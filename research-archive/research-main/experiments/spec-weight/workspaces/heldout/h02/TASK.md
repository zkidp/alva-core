# Task: H02 — Batch slot allocator: explicit status result instead of a single bool

> Held-out RFC-0005 suite · Shape: Localized API evolution (2/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic batch slot-allocator program.
It evaluates whether a request for `amount` units fits into a named slot
(slot must exist, and its free capacity `capacity - used` must be at least
`amount`). The evaluation function currently returns **a single bool**:
`true` when the claim would fit, `false` otherwise — with no distinction
between "unknown slot", "insufficient capacity", or "invalid request".
Two call sites in the same module consume that function (one maps a batch of
requests to outcome labels, one reports capacity).

The program is driven by the environment variable `H02_SCENARIO` (scenario
name) and prints deterministic lines. There is no persistence, no network, and
no wall-clock dependency.

## Required change

Change the return contract of the evaluation function from a single bool to an
**explicit status result** that distinguishes failure classes:

1. Claim would fit → success (the evaluated slot).
2. `amount < 1` → explicit error whose text is exactly `E_H02_INVALID_AMOUNT`.
3. Slot does not exist → explicit error `E_H02_NOT_FOUND`.
4. Slot exists but free capacity is insufficient → explicit error
   `E_H02_CAPACITY`.

Every existing call site must consume the new result and **preserve the error
content** (no class may be silently folded into a generic "deny"). A request
that fits must still be reported the same way as before; the capacity report
behavior must not change.

## Verification

The hidden verifier builds the project and drives the compiled program through
scenarios via `H02_SCENARIO`, then checks the exact output lines. It covers:

- preserved success behavior and the capacity report;
- explicit classification of insufficient capacity (recoverable error);
- explicit classification of an unknown slot;
- explicit classification of a zero/negative amount (fatal caller error);
- error content preserved through the request-mapping call site.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
