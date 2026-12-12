# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Boundary Classification Erratum

```text
status:
  NORMATIVE_BOUNDARY_AVAILABILITY_00_DISCOVERY_PENDING_W2_PARTIAL_SPECIFICATION_ERRATUM

date: 2026-08-24

affected:
  W2-1-BOUNDARY-ANALYSIS.md
  W2-2-BOUNDARY-ANALYSIS.md
  BOUNDARY-CLASSIFICATION-APPLICATION.md
  INDEPENDENT-WORKLOAD-PATTERN.md
  DISCOVERY-FREEZE.md
```

## Error

```text
Original:
  W2-1 = BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE
  W2-2 = BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE

Corrected:
  W2-1 = BOUNDARY_PARTIALLY_SPECIFIED
  W2-2 = BOUNDARY_PARTIALLY_SPECIFIED

Reason:
  The frozen authoritative task body itself supplies normative components
  of each blocking boundary.

  W2-1:
    Incomplete/Complete state vocabulary and pause-at-EOF requirement are
    authoritative; the grammar-dependent mid-construct boundary remains
    unspecified.

  W2-2:
    resumability with additional input is authoritative; the exact API,
    checkpoint representation, and grammar-dependent checkpoint semantics
    remain unspecified.

  Therefore frozen decision-function branch C is satisfied before branch F.
  "No complete contract" does NOT equal ABSENT; PARTIALLY_SPECIFIED is the
  class designed for exactly this case.
```

## Corrected aggregate

```text
BOUNDARY_ALREADY_SURFACED                   = 0
BOUNDARY_EXISTS_BUT_UNLINKED                = 1  (W3-1)
BOUNDARY_PARTIALLY_SPECIFIED                = 2  (W2-1, W2-2)
BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE   = 0
BOUNDARY_AUTHORITY_AMBIGUOUS                = 0
UNKNOWN                                     = 0
```

## Unchanged

```text
W3-1 = BOUNDARY_EXISTS_BUT_UNLINKED (accepted)
original analysis/classification/pattern/audit/freeze files: NOT rewritten
search-universe manifest: unchanged (f2aef69)
```
