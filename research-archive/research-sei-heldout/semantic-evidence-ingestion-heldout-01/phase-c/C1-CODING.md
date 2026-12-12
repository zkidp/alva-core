# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase C1 Coding

```text
status          : FROZEN
date            : 2026-08-24
authorization   : SEMANTIC_EVIDENCE_INGESTION_HELDOUT_01_PHASE_C1_AUTHORIZED
input           : Phase-B frozen denominator (PHASE-B-FREEZE.md, 3cf0c8d)
EvidenceRecord  : NOT viewed (INTERFACE-LOCK remains unopened for coding)
```

## Frozen definitions applied

```text
machine_actionable = YES iff:
  the COMPLETE semantic content needed to evaluate the frozen obligation is
  deterministically consumable as a checking predicate, relation, or oracle
  WITHOUT a human supplying a missing semantic/domain rule.

PARTIAL iff: some machine-usable semantic content exists, but a human must
  still supply part of the rule/boundary/interpretation.

NO otherwise.

provenance_sufficient = YES iff all of:
  immutable captured authoritative bytes; SHA-256; stable task identity;
  capture timestamp; repository/project identity; frozen base-commit
  identity (repository context is part of the bundle); exact evidence
  location.
```

## Per-obligation coding (7 obligations)

| obligation | machine_actionable | provenance_sufficient | eligible |
|---|---|---|---|
| W1-1 | YES | YES | **YES** |
| W1-2 | YES | YES | **YES** |
| W2-1 | PARTIAL | YES | NO |
| W2-2 | PARTIAL | YES | NO |
| W3-1 | PARTIAL | YES | NO |
| W5-1 | PARTIAL | YES | NO |
| W6-1 | PARTIAL | YES | NO |

## Evidence and reasoning (per obligation)

### W1-1 — `Result.Uint()` must not silently overflow

`machine_actionable = YES`: the rule is fully specified in the frozen body —
numbers exceeding the `uint64` maximum (e.g., `18446744073709551616` =
2^64) must parse with `ok = false` so the caller falls back to float
conversion; the reproduction gives the exact input and expected behavior.
No missing semantic/domain rule must be supplied by a human.

`provenance_sufficient = YES`: captured issue bytes + SHA-256, stable
identity (tidwall/gjson#394), capture timestamp, repo identity, frozen
base commit, exact evidence location all present.

### W1-2 — `Result.Int()` must not silently overflow

Same structure as W1-1 (`int64` range; reproduction output shows `Int()`
returns 0 on the overflowing input). `machine_actionable = YES`,
`provenance_sufficient = YES`.

### W2-1 — incomplete-state reporting at EOF

`machine_actionable = PARTIAL`: the behavioral rule (EOF mid-construct ->
report incomplete instead of hard error) is machine-checkable for concrete
inputs, but determining which inputs are "mid-construct" depends on the
parser grammar's semantics, which the authoritative bundle does not fully
specify; a human must supply that grammar/domain boundary to form a general
checking predicate.

`provenance_sufficient = YES`.

### W2-2 — resumable parsing

`machine_actionable = PARTIAL`: the capability behavior (resume with new
input) is checkable for concrete chunked inputs, but the general rule and
the API shape are not fully determined by the authoritative material; a
human must supply interface/grammar details.

`provenance_sufficient = YES`.

### W3-1 — driver.Valuer type alias validates actual value

`machine_actionable = PARTIAL`: the concrete reported case (two-element
`Tags` slice with `Length(1,3)` must pass regardless of value/pointer
receiver) is deterministically checkable, but generalizing the
`driver.Valuer` unwrapping rule requires the validator's domain semantics,
which the authoritative body does not fully determine (the supporting
comment disputes the classification; supporting evidence does not override,
but the general rule boundary is still underspecified).

`provenance_sufficient = YES`.

### W5-1 — behavior preservation after unsafe bounds-check removal

`machine_actionable = PARTIAL`: preserving current observable behavior is
checkable for concrete indices via before/after equivalence, but the
COMPLETE behavioral boundary of the deque access functions requires the
library's full domain semantics, which the authoritative body does not
enumerate; a human must supply the full expected-behavior oracle.

`provenance_sufficient = YES`.

### W6-1 — no SA4023 nil-pointer panic

`machine_actionable = PARTIAL`: the required outcome (linter completes
without panicking) is explicit and machine-checkable once a triggering
input exists, but the triggering conditions are NOT reproduced in the
frozen bundle (no public reproducer; maintainer could not reproduce). A
human must supply the missing reproduction/trigger, so the complete
semantic content is not deterministically consumable from the authoritative
material alone.

`provenance_sufficient = YES`.

## Eligibility summary

```text
eligible obligations : W1-1, W1-2  (2)
per workload         : W1=2  W2=0  W3=0  W5=0  W6=0
codeable workloads   : W1 only (1/6)

W4 = NON-CODEABLE (zero obligations in the frozen denominator; no C1 record
is fabricated for it).
```

## Not coded in C1

```text
generic_interface_representable / requires_domain_specific_core_semantics /
semantic_loss / provenance_preserved   : NOT coded (Phase C2)
adapter design / relation_handle design: NO
checker/core/compiler change           : NO
```
