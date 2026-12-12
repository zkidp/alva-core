# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Phase A Execution Erratum

```text
status:
  NORMATIVE_BOUNDARY_ELIGIBILITY_00_PHASE_A_PENDING_FROZEN_SCANNER_REEXECUTION

date: 2026-08-24
```

## deviation

```text
executed scanner (13e6a63) stopped at the FIRST non-JUNK issue before
base-commit / acceptance / remaining frozen screens. If that issue failed a
later screen, the whole repository was marked NO_CANDIDATE instead of
continuing to scan.
```

## frozen function

```text
Scan A then B; for EVERY issue run ALL frozen screens in order (JUNK ->
pre-T0 base commit -> acceptance filename predicate -> exclusions /
provenance); take the FIRST issue surviving ALL screens.
```

## observed outcome effect

```text
ACTUALLY OUTCOME-BEARING.

santhosh-tekuri/jsonschema was previously NO_CANDIDATE ("no pre-T0 base
commit") because the first non-JUNK issue (#75) failed the base-commit
screen. The corrected scanner continued and found issue #261, which
survives ALL frozen screens (pre-T0 base commit present; acceptance
artifacts present). santhosh-tekuri/jsonschema is now ELIGIBLE (C05), and
the validation domain's second selected workload changed from
ajv-validator/ajv#2649 to santhosh-tekuri/jsonschema#261.
```

## rerun

```text
REQUIRED and COMPLETED with the corrected tool (frozen total function).
Source universe / order / domain mapping unchanged.
```

## semantic funnel classification

```text
NOT STARTED.
```

## mileusna/ical (404)

```text
Repository not found / acquisition unavailable -> NO_CANDIDATE (kept).
Execution-time source-availability case, transparently recorded. It is the
third date-time source; the first two sources satisfy 2/domain, so domain
selection is unaffected.
```

## Revised eligible / selected

```text
eligible: 24 (was 23)
NO_CANDIDATE: square/go-jose, mileusna/ical (404), zoumo/goset (3, was 4)
selected: 18 = 9 domains x 2/domain (18 distinct repositories)
  validation domain now: xeipuuv/gojsonschema#292,
                          santhosh-tekuri/jsonschema#261
```

## Original records

```text
13e6a63 Phase-A records retained as history (not overwritten).
```
