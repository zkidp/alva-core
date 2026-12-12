# SPEC-AVAIL-00 — Phase C Reporting Count Erratum

```text
status:
  PHASE_C_REPORTING_COUNT_ERRATUM

date        : 2026-08-24
authorization: HOLD_SPEC_AVAIL_PHASE_D_PENDING_COUNT_ERRATUM

affected record:
  PHASE-C-FREEZE.md (commit 0cd5bf3)
```

## Error

```text
The aggregate machine_actionable_pre_T0 count in PHASE-C-FREEZE.md
incorrectly reports W4-1 as NO even though both:
  C1-SPECIFICATION-CODING.md
and
  PHASE-C-FREEZE.md row-level table
freeze W4-1 as YES.
```

## Authoritative row-level value

```text
W4-1 machine_actionable_pre_T0 = YES
```

## Correct aggregate

```text
machine_actionable_pre_T0:
  YES     = 3 (W3-1, W3-2, W4-1)
  PARTIAL = 4 (W2-1, W4-2, W5-2, W6-1)
  NO      = 0
```

## Unchanged (verified correct)

```text
acceptance_or_test_encodes_it:
  YES=1  PARTIAL=1  NO=5

domain_knowledge_required:
  YES=0  PARTIAL=5  NO=2

checking_system_visible_pre_T0:
  YES=0  PARTIAL=0  NO=7

current_checker_relation_support:
  YES=0  PARTIAL=0  NO=7
```

## Declarations

```text
row-level coding changed        : NO
obligation denominator changed  : NO
source status changed           : NO
C1 coding changed               : NO
C2 coding changed               : NO
checker/compiler changed        : NO
bottleneck classes computed     : NO
workload diagnoses computed     : NO
packet outcome computed         : NO
```

## Consumption rule for Phase D

```text
Phase D MUST consume the frozen row-level values plus this erratum,
not the stale aggregate line in PHASE-C-FREEZE.md (0cd5bf3).
```

The original `PHASE-C-FREEZE.md` is intentionally not rewritten; the error
remains visible in history and this follow-up erratum is the authoritative
correction.

```text
SPEC_AVAIL_PHASE_D_READY_FOR_REVIEW
```
