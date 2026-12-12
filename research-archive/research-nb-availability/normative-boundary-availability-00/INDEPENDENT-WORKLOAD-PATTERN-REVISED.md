# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Independent-Workload Pattern (Revised)

```text
status : FROZEN (erratum applied)
```

## Independence mapping (unchanged)

```text
W2-1 + W2-2 = ONE independent workload/source task (alecthomas/participle#192)
W3-1        = ONE independent workload/source task (go-ozzo/ozzo-validation#174)
```

## Per-independent-workload pattern (revised)

| independent workload | obligations | boundary classes |
|---|---|---|
| participle#192 | W2-1, W2-2 | PARTIALLY_SPECIFIED (2/2) |
| ozzo-validation#174 | W3-1 | EXISTS_BUT_UNLINKED (1/1) |

## Recurrence across independent workloads (unchanged conclusion)

```text
PARTIALLY_SPECIFIED  : occurs in 1/2 independent workloads — NO recurrence
EXISTS_BUT_UNLINKED  : occurs in 1/2 independent workloads — NO recurrence
=> no research direction is authorized by this packet.
```

## Informational read (revised)

```text
participle#192:
  the normative requirement exists but the boundary is only partially
  specified -> explicit boundary completion / elicitation may deserve
  further study (NOT "contract authoring because absent").

ozzo#174:
  a complete normative rule already existed pre-T0 but the task failed to
  surface it -> surfacing/linking problem.
```
