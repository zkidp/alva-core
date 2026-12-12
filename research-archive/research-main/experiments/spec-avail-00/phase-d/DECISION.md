# SPEC-AVAIL-00 — Packet Decision

```text
packet_outcome:
  MIXED

date    : 2026-08-24
status  : SPEC_AVAIL_00_CLOSED_MIXED
```

## Stated facts

```text
- only W3 is INGESTION_DOMINANT (1/6 workloads);
- pooled 3 INGESTION_BLOCKED obligations do not satisfy workload
  replication (replication unit is the workload);
- W1 is non-codeable because it has zero adjudicable obligations;
- four PARTIAL_UNRESOLVED obligations remain denominator-only
  (W2-1, W4-2, W5-2, W6-1);
- SOURCE_AMBIGUOUS obligations remain excluded from adjudicable counts
  (W1-1, W5-1, W6-2);
- no outcome authorizes a language/compiler/checker feature;
- error-exclusion efficacy remains DEFERRED.
```

## Workload snapshot

```text
W1 NON-CODEABLE
W2 MIXED
W3 INGESTION_DOMINANT
W4 MIXED
W5 MIXED
W6 MIXED

codeable workloads = 5/6
```

## Obligation snapshot

```text
AVAILABILITY_BLOCKED        = 0
INGESTION_BLOCKED           = 3
CHECKING_CAPABILITY_BLOCKED = 0
PARTIAL_UNRESOLVED          = 4
CURRENTLY_SUPPORTED         = 0
```
