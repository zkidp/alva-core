# Task: T13 — Delivery stops: order by due date with a priority tie-break

> CONFIRMATORY-01 held-out suite · Wave 5 · Shape: ordering / tie-breaking
> semantics.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic delivery-route module
(`t13.lane`). Stops have an `id`, a `due` day, and a `priority`. The current
`order` sorts stops by `due` ascending; equal due days keep their original
input order (stable). The driver prints `STOP <id> <due> <priority>` per
stop, then `TOTAL <n>`; an empty list prints `EMPTY`. It is driven by
`T13_SCENARIO`.

## Required change

Add a **secondary tie-break**: when two stops have the same `due`, order
them by `priority` **descending**; fully equal stops (same due and same
priority) must still keep their original input order (stable).

The `STOP <id> <due> <priority>` / `TOTAL <n>` / `EMPTY` output formats must
not change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T13_SCENARIO` and checks exact output lines: preserved distinct-due
ordering, the new priority tie-break on equal due days, stable full-tie
ordering, single-element, and empty behavior.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
