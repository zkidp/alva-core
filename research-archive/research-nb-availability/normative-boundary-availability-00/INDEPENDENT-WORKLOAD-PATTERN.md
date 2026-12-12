# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Independent-Workload Pattern

```text
status : FROZEN (discovery)
```

## Independence mapping (frozen)

```text
W2-1 + W2-2 = ONE independent workload/source task (alecthomas/participle#192)
W3-1        = ONE independent workload/source task (go-ozzo/ozzo-validation#174)
```

## Per-independent-workload pattern

| independent workload | obligations | boundary classes |
|---|---|---|
| participle#192 | W2-1, W2-2 | ABSENT_IN_FROZEN_SEARCH_UNIVERSE (2/2) |
| ozzo-validation#174 | W3-1 | EXISTS_BUT_UNLINKED (1/1) |

## Recurrence across independent workloads

```text
BOUNDARY_EXISTS_BUT_UNLINKED:
  occurs in 1/2 independent workloads (ozzo#174) — NO cross-workload
  recurrence.

BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE:
  occurs in 1/2 independent workloads (participle#192) — NO cross-workload
  recurrence.

=> Neither direction (surfacing/linking nor explicit-contract authoring) is
   supported by cross-workload recurrence from this exploratory packet.
```

## Informational read

```text
The two independent workloads split:
- participle#192: the missing partial-parsing/resume boundaries are NOT
  present anywhere in the frozen search universe (supports the
  contract-authoring direction locally);
- ozzo#174: the driver.Valuer boundary WAS documented pre-T0 in the
  repository README but was not surfaced by the issue (supports the
  surfacing/linking direction locally).
No obligation-majority or workload-majority gate is applied.
```
