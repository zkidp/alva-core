# W1 — Maintenance Work-Order Priority Scheduler

Domain specification only. This document defines what a correct program must
do; it says nothing about how any language should implement it.

## Task objective

Given a set of maintenance work orders and a daily capacity, produce a
deterministic day-by-day schedule that honors priority, due date, and
capacity, and identify any orders that cannot be scheduled within the
planning horizon.

## Inputs and types

```text
orders: list of work orders
  id           : string (non-empty, unique within input)
  priority     : integer 1..5 (1 = highest)
  due_date     : string "YYYY-MM-DD"
  duration_days: integer >= 1
  requested_by : string (any non-empty string)
capacity_per_day : integer >= 1   (total duration units per day)
horizon_days     : integer >= 1
```

## Outputs and types

```text
schedule    : list of { day: integer 1..horizon_days, order_ids: [string] }
unscheduled : list of order ids that could not be placed
```

The output always contains exactly `horizon_days` schedule entries (some
`order_ids` lists may be empty).

## Deterministic semantics (rules)

```text
R1  Validate input. Malformed input (unknown field, missing field, wrong
    type, duplicate id, priority outside 1..5, capacity_per_day < 1,
    horizon_days < 1, duration_days < 1) yields a single validation error
    output: { "error": "<message>" } and no schedule.
R2  Build the processing order: sort all orders by
    (priority ascending, due_date ascending, id ascending).
R3  Process orders in that order. Place each order into the EARLIEST day
    d in 1..horizon_days such that the day's accumulated duration plus the
    order's duration_days does not exceed capacity_per_day.
R4  If no such day exists, the order is unscheduled (appended to
    unscheduled in processing-order sequence).
R5  Day loads are the sum of duration_days of orders placed in that day.
R6  Tie-breaking is fully determined by R2 (no other tie-break is applied).
R7  Empty orders list yields horizon_days empty schedule entries and an
    empty unscheduled list.
R8  The schedule is deterministic: identical input always produces
    identical output.
```

## Invariants

```text
I1  Every order appears exactly once: either in exactly one day's
    order_ids or in unscheduled; never both, never missing.
I2  No day's total duration exceeds capacity_per_day.
I3  Output orderings are deterministic per R2/R3/R4.
```

## Examples

```text
orders: [{id:"A", priority:1, due_date:"2026-09-01", duration_days:2, requested_by:"ops"},
         {id:"B", priority:2, due_date:"2026-08-20", duration_days:1, requested_by:"ops"}]
capacity_per_day: 2, horizon_days: 3
=> schedule: [{day:1, order_ids:["A"]}, {day:2, order_ids:["B"]}, {day:3, order_ids:[]}]
   unscheduled: []
```
