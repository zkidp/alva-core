# Task: T15 — Claim validation: split one rejection into a distinct error taxonomy

> CONFIRMATORY-01 held-out suite · Wave 5 · Shape: error taxonomy evolution.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic insurance-claim module
(`t15.claim`). Claims have an `id`, a `body`, and an `amount`. The current
`check` rejects any invalid claim with a single generic error
`E_T15_REJECT`; valid claims pass. `process` runs a list of claims and
prints `OK <id>` or `REJECT <id> <error>` per claim. It is driven by
`T15_SCENARIO`.

Invalid means: empty id, empty body, `amount < 1`, or `amount > 1000`.

## Required change

Replace the single generic error with a **distinct error taxonomy** that
preserves the failure class through propagation:

```text
empty id       -> E_T15_BAD_ID
empty body     -> E_T15_EMPTY_BODY
amount < 1     -> E_T15_BAD_AMOUNT
amount > 1000  -> E_T15_OVER_LIMIT
```

Each rejected claim must print its specific class (no collapsing), valid
claims must still print `OK <id>`, and the `OK` / `REJECT <id> <error>`
formats must not change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T15_SCENARIO` and checks exact output lines: preserved valid-claim
behavior and the four distinct rejection classes propagating through the
caller.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
