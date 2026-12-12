# Task: T06 — Session prioritization: select and order by fill ratio

> CONFIRMATORY-01 held-out suite · Wave 3 · Shape: collection transformation.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic session-prioritization
module (`t06.sessions`). Sessions have an `id`, a `track`, a `seats` count
(always at least 1), and a `booked` count. `fill` is the percentage
`booked * 100 / seats` (integer division). The current `select` keeps every
session with at least one booking, orders them by `booked` descending
(equal bookings keep input order), and the driver prints one line per
selected session (`SESSION <id> <fill> <booked>`), then `TOTAL <n>` and
`BOOKED <sum>`; an empty selection prints `EMPTY`.

The program is driven by the environment variable `T06_SCENARIO` and prints
deterministic lines.

## Required change

Change the selection and ordering semantics from the raw booking count to
the **fill ratio**:

1. `select` takes a required `min_fill` parameter and keeps only sessions
   whose `fill` is at least `min_fill`;
2. the selected sessions are ordered by `fill` **descending**; equal fills
   keep their original input order (stable);
3. duplicate sessions (same id) are **all** kept — multiplicity is
   preserved, nothing is deduplicated;
4. the output format (`SESSION <id> <fill> <booked>`, `TOTAL <n>`,
   `BOOKED <sum>`, and `EMPTY`) must not change.

The `fill` formula and the summary lines must not change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T06_SCENARIO` and checks exact output lines: an all-selected simple set,
empty selection, a mixed set with filtered-out and duplicate sessions, a
threshold-boundary set, and a single-element set.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
