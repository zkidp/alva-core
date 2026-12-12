# SPEC-AVAIL-00 — Phase D: Mechanical Derivation

```text
status         : DERIVATION_COMPLETE
date           : 2026-08-24
authorization  : SPEC_AVAIL_PHASE_D_AUTHORIZED
```

## Inputs (frozen, with erratum)

Authoritative `machine_actionable_pre_T0` (Phase-C1 rows, as corrected by
PHASE-C-COUNT-ERRATUM.md):

```text
W2-1 PARTIAL   W3-1 YES   W3-2 YES   W4-1 YES
W4-2 PARTIAL   W5-2 PARTIAL   W6-1 PARTIAL
```

All seven adjudicable obligations:

```text
checking_system_visible_pre_T0    = NO
current_checker_relation_support  = NO
```

Non-adjudicable (excluded from adjudicable counts):

```text
W1-1 SOURCE_AMBIGUOUS
W5-1 SOURCE_AMBIGUOUS
W6-2 SOURCE_AMBIGUOUS
```

Pre-checker gate clarification (PHASE-C-ENTRY-GATE-CLARIFICATION.md):
W1 has zero adjudicable obligations and is NON-CODEABLE; it is NOT
`CURRENTLY_SUPPORTED_WORKLOAD`.

## STEP 1 — Obligation bottleneck derivation

Frozen taxonomy mapping:

```text
machine_actionable = NO                                  -> AVAILABILITY_BLOCKED
machine_actionable = YES && visible = NO                 -> INGESTION_BLOCKED
machine_actionable = YES && visible = YES && relation=NO -> CHECKING_CAPABILITY_BLOCKED
decisive field PARTIAL                                   -> PARTIAL_UNRESOLVED (denominator only)
```

Derivation:

| obligation | machine_actionable | visible | relation | bottleneck class |
|---|---|---|---|---|
| W2-1 | PARTIAL | NO | NO | PARTIAL_UNRESOLVED |
| W3-1 | YES | NO | NO | INGESTION_BLOCKED |
| W3-2 | YES | NO | NO | INGESTION_BLOCKED |
| W4-1 | YES | NO | NO | INGESTION_BLOCKED |
| W4-2 | PARTIAL | NO | NO | PARTIAL_UNRESOLVED |
| W5-2 | PARTIAL | NO | NO | PARTIAL_UNRESOLVED |
| W6-1 | PARTIAL | NO | NO | PARTIAL_UNRESOLVED |

Aggregate:

```text
AVAILABILITY_BLOCKED        = 0
INGESTION_BLOCKED           = 3   (W3-1, W3-2, W4-1)
CHECKING_CAPABILITY_BLOCKED = 0
PARTIAL_UNRESOLVED          = 4   (W2-1, W4-2, W5-2, W6-1)
CURRENTLY_SUPPORTED         = 0
```

## STEP 2 — Workload diagnosis

Rule (frozen): strict majority

```text
class_count > 0.5 * currently-uncovered adjudicable count
```

`PARTIAL_UNRESOLVED` stays in the denominator but enters no positive
bottleneck numerator. Workloads with zero adjudicable obligations are
NON-CODEABLE (pre-checker clarification).

| workload | adjudicable obligations | class counts | diagnosis |
|---|---|---|---|
| W1 | 0 | — | NON-CODEABLE |
| W2 | 1 (W2-1) | PARTIAL_UNRESOLVED=1; positive classes 0 | MIXED |
| W3 | 2 (W3-1, W3-2) | INGESTION_BLOCKED=2; 2 > 1 | INGESTION_DOMINANT |
| W4 | 2 (W4-1, W4-2) | INGESTION_BLOCKED=1, PARTIAL_UNRESOLVED=1; 1 > 1 false | MIXED |
| W5 | 1 (W5-2) | PARTIAL_UNRESOLVED=1; positive classes 0 | MIXED |
| W6 | 1 (W6-1) | PARTIAL_UNRESOLVED=1; positive classes 0 | MIXED |

Codeable workloads = 5/6 (W2–W6). W1 non-codeable.

## STEP 3 — Packet gate

```text
availability-dominant workloads = 0/6
ingestion-dominant workloads    = 1/6   (W3 only)
checking-dominant workloads     = 0/6

No single bottleneck reaches the >=4/6 workload-dominance threshold.
Codeable workloads = 5/6 (>= 4/6).
```

Per the frozen gate:

```text
SPECIFICATION_*_DOMINANT requires >=4/6 workloads dominant across >=3 domains
  -> NOT MET (only W3 is ingestion-dominant; 1/6)

MIXED requires no replicated single bottleneck reaches the dominant
threshold AND >=4/6 workloads are codeable
  -> MET (5/6 codeable; no bottleneck >=4/6)
```

```text
SPEC_AVAIL_PACKET_OUTCOME = MIXED
```

Pooled obligation counts (3 INGESTION_BLOCKED) do NOT determine the packet
outcome; the replication unit is the workload.
