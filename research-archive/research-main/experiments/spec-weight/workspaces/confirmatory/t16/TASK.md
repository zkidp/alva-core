# Task: T16 — Till transfer: add a minimum-remaining precondition with no partial effect

> CONFIRMATORY-01 held-out suite · Wave 5 · Shape: multi-step transactional /
> business rule change.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic till-transfer module
(`t16.till`). Accounts have an `id` and a `balance`. `transfer(accounts,
from, to, amount)` applies a multi-step precondition chain and returns the
updated account list on success:

```text
amount >= 1
from and to accounts exist
from.balance >= amount
```

On any failure the operation is rejected and **no balance changes** (the
original list is returned). The driver prints `BEFORE <id> <balance>` for
every account, then `AFTER <id> <balance>` and `STATUS <OK|ERR>`. It is
driven by `T16_SCENARIO`.

## Required change

Add a new precondition to the chain: after a successful transfer the `from`
account must keep at least `100` remaining:

```text
from.balance - amount >= 100
```

All existing preconditions and the no-partial-effect rule must stay: a
transfer that violates the floor must fail with both balances unchanged.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T16_SCENARIO` and checks exact output lines: preserved success and existing
failure behavior, and the new floor precondition (failure leaves both
balances unchanged).

The workspace exposes only the program state and this task; the verifier is
not visible to you.
