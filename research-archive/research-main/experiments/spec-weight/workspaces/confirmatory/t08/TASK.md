# Task: T08 — Alert triage: unify the priority rule into one shared source

> CONFIRMATORY-01 held-out suite · Wave 4 · Shape: semantic refactor.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic alert-triage module
(`t08.alert`). Alerts have an `id` and a `severity` (`low` or `high`). The
priority rule is: `high` alerts are `urgent`, everything else is `normal`.
The rule currently exists **in two places**: the line renderer (prints
`ALERT <id> <urgent|normal>` per alert) and the urgent counter (prints
`URGENT <n>`). Both agree for the current severity vocabulary.

The program is driven by `T08_SCENARIO` and prints deterministic lines.

## Required change

Refactor the priority rule into a **single shared semantic source**, and add
a new severity:

1. Introduce a shared `priority(alert)` function whose value is
   `urgent` when the severity is `high` or the **new** severity `critical`,
   and `normal` otherwise.
2. Both existing consumers must use `priority` — their output formats are
   unchanged.
3. Add a new caller `summary(alerts)` that also uses `priority`: it prints
   `SUM <id> <urgent|normal>` per alert, then `URGENT <n>` and
   `NORMAL <m>` counts.

The `ALERT <id> <label>` / `URGENT <n>` formats must not change, and the
`low` / `high` behavior must be exactly preserved.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T08_SCENARIO` and checks exact output lines: preserved low/high behavior,
the new `critical` severity classified as urgent everywhere, and the summary
caller agreeing with the existing consumers.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
