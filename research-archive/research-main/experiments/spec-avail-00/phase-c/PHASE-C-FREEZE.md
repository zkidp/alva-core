# SPEC-AVAIL-00 — Phase C Freeze

```text
status            : SPEC_AVAIL_PHASE_D_READY_FOR_REVIEW
freeze_date       : 2026-08-24
branch            : zkidp/alva-research codex/spec-avail-00
authorization     : SPEC_AVAIL_PHASE_C_AUTHORIZED
```

## References

```text
phase_b_freeze              : PHASE-B-FREEZE.md (commit 5840866)
gate clarification          : PHASE-C-ENTRY-GATE-CLARIFICATION.md (commit 0feb45b)
                              sha256 85E03099E53AEB1915219FD103F039FC8145483322D19438E701481912F6097D
phase_c1                    : commit bf6181f
  C1-SPECIFICATION-CODING.md 580A3F1A7A9160796B073613531EF1A9818CA17EFDD73AB3E5EC19FF64412FD3
  C1-CODING-AUDIT.md         303BF66963D2E176BA8EE911C4728B9C69608FD8D85A3123026BC97A2A160C28
phase_c2                    : commit 7d01297
  C2-CHECKER-CODING.md        8455C9A1866E82315FEEA6CAB9335C6AA4280FDBB01A892C2BCA85CD33B83990
  C2-CODING-AUDIT.md          57FD1F3DD21FA0DCEA101BE9CA9DAAB68372F6946D91B02427D29C66714B2874
checking baseline           : cd73ae8 (HEAD cd73ae8c653953289ee758ce24e4821f1b4c5108)
```

## Adjudicable obligations (7)

```text
W2-1  W3-1  W3-2  W4-1  W4-2  W5-2  W6-1
```

## Non-adjudicable obligations (3, preserved separately)

```text
W1-1  SOURCE_AMBIGUOUS
W5-1  SOURCE_AMBIGUOUS
W6-2  SOURCE_AMBIGUOUS
```

## Raw Phase-C field values (frozen, NO derivation)

| obligation | machine_actionable_pre_T0 | acceptance_or_test_encodes_it | domain_knowledge_required | checking_system_visible_pre_T0 | current_checker_relation_support |
|---|---|---|---|---|---|
| W2-1 | PARTIAL | NO | PARTIAL | NO | NO |
| W3-1 | YES | PARTIAL | PARTIAL | NO | NO |
| W3-2 | YES | YES | PARTIAL | NO | NO |
| W4-1 | YES | NO | NO | NO | NO |
| W4-2 | PARTIAL | NO | NO | NO | NO |
| W5-2 | PARTIAL | NO | PARTIAL | NO | NO |
| W6-1 | PARTIAL | NO | PARTIAL | NO | NO |

Raw field counts (reported, not interpreted):

```text
machine_actionable_pre_T0  : YES=2 (W3-1,W3-2)  PARTIAL=4 (W2-1,W4-2,W5-2,W6-1)  NO=1 (W4-1)
acceptance_or_test_encodes_it : YES=1 (W3-2)  PARTIAL=1 (W3-1)  NO=5
domain_knowledge_required  : YES=0  PARTIAL=5  NO=2 (W4-1,W4-2)
checking_system_visible_pre_T0 : YES=0  PARTIAL=0  NO=7
current_checker_relation_support : YES=0  PARTIAL=0  NO=7
```

## Explicit declarations

```text
bottleneck classes computed    : NO
workload diagnoses computed    : NO
packet-level gate evaluated    : NO
error-exclusion efficacy tested: NO
compiler/checker modified      : NO
PARTIAL_UNRESOLVED derived     : NO (Phase D)
```

## Phase-D entry boundary

Phase D may mechanically derive bottleneck classes (AVAILABILITY_BLOCKED /
INGESTION_BLOCKED / CHECKING_CAPABILITY_BLOCKED / CURRENTLY_SUPPORTED /
PARTIAL_UNRESOLVED), workload majority, the >=4/6 replication threshold, and
the packet outcome from these frozen raw values, applying the pre-checker
gate clarification (zero-adjudicable workloads are non-codeable). No Phase-D
calculation is performed in this file.

```text
SPEC_AVAIL_PHASE_D_READY_FOR_REVIEW
```
