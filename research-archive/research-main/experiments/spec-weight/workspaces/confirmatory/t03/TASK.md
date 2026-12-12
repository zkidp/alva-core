# Task: T03 — Energy budget: cross-module change to "what counts against the limit"

> CONFIRMATORY-01 held-out suite · Wave 2 · Shape: cross-module semantic
> change.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic energy-accounting program
with three modules:

- `t03.meter` defines devices (`id`, `mode`, `watts`). `consumption` returns
  the device's energy draw: `watts` for `normal` devices, half the watts for
  `eco` devices.
- `t03.budget` defines a budget verdict. `verdict` sums the consumption of
  every device, then reports `OK` when the total is at most the limit and
  `OVER` otherwise. The verdict is a record with a status string and the
  total.
- `t03.main` drives the program from the environment variable `T03_SCENARIO`
  and prints deterministic lines: `VERDICT <status> <total>`.

## Required change

Change the **budget semantics across the module boundary**: `eco` devices
are now exempt from the budget limit — their consumption is informational
only and does **not** count against the limit.

Concretely:

1. In `t03.meter`, add a `budgetable` function that returns the amount of a
   device's consumption that counts against the budget: `0` for `eco`
   devices, the normal consumption for every other mode.
2. In `t03.budget`, `verdict` must now total the **budgetable** amounts
   (not raw consumption), and the verdict record must additionally carry the
   number of `eco` devices seen.
3. In `t03.main`, when the eco count is greater than zero, print
   `ECO <n>` before the verdict line; otherwise print only the verdict line.

The `consumption` function, the `OK`/`OVER` rule (total ≤ limit), the
verdict-line format `VERDICT <status> <total>`, and the empty-list behavior
(`VERDICT OK 0`) must not change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T03_SCENARIO` and checks exact output lines: preserved OK/empty behavior,
eco exemption in the total, the `ECO <n>` line, and an over-budget case that
stays over even after exemption.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
