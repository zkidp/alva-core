# SPEC-ACTIONABILITY-00 — Discovery Completeness Erratum

```text
status:
  SPEC_ACTIONABILITY_00_DISCOVERY_COMPLETENESS_ERRATUM

date: 2026-08-24

affected:
  discovery/W5-1-ANALYSIS.md   (completion_status)
  discovery/DISCOVERY-AUDIT.md (aggregate)
  discovery/DISCOVERY-FREEZE.md (aggregate)
```

## Error

```text
Original W5-1 coding:
  COMPLETE_FROM_EXISTING_EVIDENCE

Corrected coding:
  PARTIAL_AFTER_BINDING

Reason:
  The frozen regression suite is an admissible executable witness and
  supplies a deterministic regression oracle for exercised behaviors,
  but it does not exhaustively determine the full observable-behavior
  boundary of Front/Back/At/Set. The original record itself explicitly
  acknowledged unexercised behaviors outside the witnessed oracle.
  Therefore COMPLETE criterion 2 was not satisfied.
```

## Corrected W5-1 fields

```text
missing_info_classes:
  MISSING_ORACLE

completion_operations:
  [DISCOVER, LINK]

completion_status:
  PARTIAL_AFTER_BINDING

would_be_machine_actionable_after_completion:
  PARTIAL

test suite role:
  admissible executable witness supplying a deterministic PARTIAL
  regression oracle for the behaviors exercised by the frozen suite,
  NOT a complete behavioral oracle for the full frozen obligation.
```

## Corrected aggregate

```text
A = COMPLETE_FROM_EXISTING_EVIDENCE      = 0
B = PARTIAL_AFTER_BINDING                = 1  (W5-1)
C = NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE = 4
D = UNKNOWN                              = 0
```

## Unchanged

```text
W2-1 / W2-2 / W3-1 / W6-1 : unchanged (all NOT_COMPLETABLE)
missing-info taxonomy application : unchanged
pre-T0 availability map           : unchanged
evidence universe / authority rules : unchanged
original W5-1-ANALYSIS.md / DISCOVERY-AUDIT.md / DISCOVERY-FREEZE.md :
  NOT rewritten (kept as history)
```
