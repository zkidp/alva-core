# W4 — Event-Log Aggregator with Deduplication

Domain specification only. This document defines what a correct program must
do; it says nothing about how any language should implement it.

## Task objective

Given a stream of structured log events, group events by key, deduplicate
identical payloads within each group, and emit a per-key summary with total
counts, distinct-payload counts, and first/last timestamps. Invalid events
are dropped and counted.

## Inputs and types

```text
events: list of events
  ts         : integer (epoch milliseconds)
  service    : string (non-empty)
  level      : "debug" | "info" | "warn" | "error" | "critical"
  message_id : string (non-empty)
  payload    : string (may be empty)
```

## Outputs and types

```text
{
  summaries: [ { key, total_events, distinct_payloads, first_ts, last_ts } ],
  dropped  : integer
}
```

## Deterministic semantics (rules)

```text
R1  Event key: service + "|" + level + "|" + message_id.
R2  Group every VALID event by key.
R3  total_events      = number of valid events in the group.
R4  distinct_payloads = number of distinct payload strings in the group
    (identical payload duplicates count once).
R5  first_ts = minimum ts in the group; last_ts = maximum ts in the group
    (over all valid events in the group, including duplicates).
R6  summaries are sorted by key in ascending lexicographic order.
R7  An event is INVALID (dropped, counted in `dropped`) if any of:
      ts is not an integer;
      service is empty;
      level not in the five allowed values;
      message_id is empty.
    Invalid events never contribute to summaries.
R8  Empty events list -> summaries [] and dropped 0.
R9  Deterministic: identical input always produces identical output.
```

## Invariants

```text
I1  Every valid event contributes to exactly one key group.
I2  total_events >= distinct_payloads >= 1 for every summary.
I3  first_ts <= last_ts for every summary.
```

## Examples

```text
events: [{ts:100, service:"auth", level:"error", message_id:"m1", payload:"bad token"},
         {ts:200, service:"auth", level:"error", message_id:"m1", payload:"bad token"}]
=> summaries: [{key:"auth|error|m1", total_events:2, distinct_payloads:1,
                first_ts:100, last_ts:200}], dropped:0
```
