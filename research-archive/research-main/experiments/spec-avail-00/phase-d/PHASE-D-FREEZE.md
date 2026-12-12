# SPEC-AVAIL-00 — Phase D Freeze (Packet Close)

```text
status            : SPEC_AVAIL_00_CLOSED_MIXED
close_date        : 2026-08-24
branch            : zkidp/alva-research codex/spec-avail-00
authorization     : SPEC_AVAIL_PHASE_D_AUTHORIZED
```

## Provenance chain (frozen)

```text
phase_a_v2_freeze       : PHASE-A-V2-FREEZE.md (a1b0b70)
phase_b_freeze          : PHASE-B-FREEZE.md (5840866)
phase_c_entry_clarif.   : PHASE-C-ENTRY-GATE-CLARIFICATION.md (0feb45b)
phase_c1                : C1-SPECIFICATION-CODING.md (bf6181f)
phase_c2                : C2-CHECKER-CODING.md (7d01297)
phase_c_freeze          : PHASE-C-FREEZE.md (0cd5bf3)
phase_c_count_erratum   : PHASE-C-COUNT-ERRATUM.md (c4c261f)
checking baseline       : cd73ae8
```

## Phase-D record hashes

```text
PHASE-D-DERIVATION.md : 2863EFE3D1376D302225899429F98F7F0C424915A25B8B3E73FA84B987407B44
PHASE-D-AUDIT.md      : 971B774E01346012CF5A965409EC2C7A17734F57A381B6FD62159083D862E9B2
DECISION.md           : 312B1533A00EA1E81C0B0AD62EF5BE366CA0143BFBE5FF5C4EDC9F18BC345BD5
```

## Frozen outcome

```text
obligation-level:
  AVAILABILITY_BLOCKED        = 0
  INGESTION_BLOCKED           = 3
  CHECKING_CAPABILITY_BLOCKED = 0
  PARTIAL_UNRESOLVED          = 4
  CURRENTLY_SUPPORTED         = 0

workload-level:
  W1 NON-CODEABLE   W2 MIXED   W3 INGESTION_DOMINANT
  W4 MIXED          W5 MIXED   W6 MIXED
  codeable = 5/6

packet_outcome:
  SPEC_AVAIL_PACKET_OUTCOME = MIXED
```

## Close declarations

```text
no single bottleneck reaches the >=4/6 workload-dominance threshold
pooled obligation counts do not determine the packet outcome
W1 is non-codeable (zero adjudicable obligations; pre-checker clarification)
four PARTIAL_UNRESOLVED obligations remain denominator-only
SOURCE_AMBIGUOUS obligations remain excluded from adjudicable counts
no language/compiler/checker feature is authorized by this outcome
error-exclusion efficacy remains DEFERRED
compiler/checker modified            : NO
new evidence packet started          : NO
```

```text
SPEC_AVAIL_00_CLOSED_MIXED
```
