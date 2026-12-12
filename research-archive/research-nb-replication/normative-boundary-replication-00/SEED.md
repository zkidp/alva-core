# NORMATIVE-BOUNDARY-REPLICATION-00 — Seed

```text
status : PACKET_DRAFT (zero-code replication/discrimination packet)
date   : 2026-08-24
branch : codex/normative-boundary-replication-00
```

## One-line direction

> NORMATIVE-BOUNDARY-AVAILABILITY-00 found two boundary mechanisms, each in
> only one of two independent workloads (PARTIALLY_SPECIFIED; EXISTS_BUT_
> UNLINKED), with no cross-workload recurrence. This packet asks which
> mechanism recurs in NEW independent boundary-blocked workloads.

## Evidence basis (frozen)

```text
NORMATIVE-BOUNDARY-AVAILABILITY-00 (CLOSED /
CLOSED_MIXED_NO_REPLICATED_PATTERN):
  per-obligation: EXISTS_BUT_UNLINKED 1/3, PARTIALLY_SPECIFIED 2/3,
                  ABSENT 0/3;
  per-independent-workload: participle#192 -> PARTIALLY_SPECIFIED,
                            ozzo#174 -> EXISTS_BUT_UNLINKED;
  cross-workload recurrence: NONE.
```

## Non-claims

```text
not an authorization to implement surfacing/linking or boundary completion
not a claim that either mechanism dominates
not a claim that LLMs may infer missing contracts
```
