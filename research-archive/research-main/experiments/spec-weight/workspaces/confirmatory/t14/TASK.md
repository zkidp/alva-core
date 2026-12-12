# Task: T14 — Parking fees: extend the total API without breaking old callers

> CONFIRMATORY-01 held-out suite · Wave 5 · Shape: backward-compatible API
> extension.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic parking-fee module
(`t14.park`). Parking entries have an `id`, `hours`, and an hourly `rate`.
The public API `total(entry)` returns `hours * rate`. The driver prints
`TOTAL <id> <amount>`. It is driven by `T14_SCENARIO`.

## Required change

Add a **new, backward-compatible entry point** `extended_total(entry,
extra_hours)` that returns the original total plus the extra hours at the
same rate:

```text
extended_total(entry, extra_hours) = hours*rate + extra_hours*rate
```

The driver prints `EXTENDED <id> <amount>` for it. The existing `total` API
and its `TOTAL <id> <amount>` output must stay **exactly unchanged** — no
behavior of existing callers may be altered.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T14_SCENARIO` and checks exact output lines: preserved old `total` behavior
and correct `extended_total` results.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
