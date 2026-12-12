# Task: T09 — Transit fare: keep a new senior tier consistent across three sites

> CONFIRMATORY-01 held-out suite · Wave 4 · Shape: multi-location consistency.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic transit-fare module
(`t09.fare`). Riders have an `id`, an `age`, and a `zone` (`north` or
`south`). The fare tier rule is:

```text
age < 5        -> free   (fare 0)
5 <= age < 18  -> child  (fare 5)
age >= 18      -> adult  (fare 10)
```

The tier rule currently lives in **three separate places** that must stay
consistent: the ticket issue check (prints `ISSUE <id> <tier>`), the fare
calculation (prints `FARE <id> <amount>`), and the ticket report (prints
`REPORT <id> <tier> <amount>`). The issue check also rejects invalid riders
(age < 0 or > 120, unknown zone) with `REJECT <id>`.

The program is driven by `T09_SCENARIO` and prints deterministic lines.

## Required change

Add a new **senior** tier and apply it in **all three places**:

```text
age >= 65       -> senior (fare 5)
```

Every existing behavior must be preserved: free/child/adult tiers, fares,
formats, and the issue-check rejection rules.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T09_SCENARIO` and checks exact output lines: preserved child/adult boundary
behavior, the new senior tier appearing consistently in the issue, fare, and
report outputs, and preserved invalid-rider rejection.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
