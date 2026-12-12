# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Gate-State Erratum

```text
status:
  HOLD_NORMATIVE_BOUNDARY_ELIGIBILITY_00_FUNNEL_PENDING_GATE_STATE_NORMALIZATION_AND_W17_MULTILABEL_ADJUDICATION
date: 2026-08-24
branch: codex/normative-boundary-eligibility-00
```

## Affected records (originals retained as history)

```text
W2-FUNNEL.md, W4-FUNNEL.md, W5-FUNNEL.md, W8-FUNNEL.md, W10-FUNNEL.md,
W12-FUNNEL.md, W13-FUNNEL.md, W14-FUNNEL.md, W15-FUNNEL.md,
W16-FUNNEL.md, W17-FUNNEL.md, W18-FUNNEL.md,
FUNNEL-AUDIT.md, FUNNEL-FREEZE.md
```

## P0-1: gate-state token normalization

```text
old token:
  NOT DETERMINATE

was ambiguously used to mean:
  determinately does not satisfy the missing-class definition

correct token:
  DETERMINATE_NO
```

Frozen four-state gate labels (locked for this packet):

```text
DETERMINATE_YES
  definition applies

DETERMINATE_NO
  definition determinately does not apply

NOT_APPLICABLE
  definition structurally irrelevant

UNRESOLVED
  frozen authoritative evidence cannot determine YES vs NO
```

Consequence:

```text
No semantic proposition is changed by this normalization; classes are
unchanged.

B requires every outcome-changing gate judgment to be DETERMINATE_NO or
NOT_APPLICABLE (never UNRESOLVED).

D absorbs a valid obligation with an UNRESOLVED outcome-changing judgment
that lacks a determinately qualifying label.

C wins once >= 1 determinately qualifying label exists, even if another
outcome-changing judgment is UNRESOLVED (frozen precedence).
```

## P0-2: W17 independent multi-label adjudication

```text
Original W17 record wrote MISSING_DOMAIN_BOUNDARY as "NOT DETERMINATE as
primary label", implying MISSING_API_CONTRACT was decisive and the other
label did not need independent adjudication. This violates the frozen
multi-label rule: assign every definition that independently applies; no
forced priority.
```

Corrected W17 adjudication (labels re-adjudicated independently):

```text
VALID_SEMANTIC_OBLIGATION : YES

MISSING_TRIGGER         : NOT_APPLICABLE
MISSING_DOMAIN_BOUNDARY : UNRESOLVED
MISSING_STATE_SPACE     : NOT_APPLICABLE
MISSING_API_CONTRACT    : DETERMINATE_YES

class:
  C = BOUNDARY_BLOCKED_QUALIFYING

C precedence:
  EXERCISED — qualifies via MISSING_API_CONTRACT = DETERMINATE_YES even
  though MISSING_DOMAIN_BOUNDARY = UNRESOLVED.
```

Rationale for `MISSING_DOMAIN_BOUNDARY : UNRESOLVED`:

```text
The authoritative text does not determine which attributes/loggers fall
within the proposed central-masking feature, but the frozen evidence is
insufficient to decide whether that scope gap is a MISSING_DOMAIN_BOUNDARY
("complete set/boundary of domain cases") or merely a component of the
undefined API contract. Per the frozen unresolved-label adjudication, do
not guess -> UNRESOLVED. UNRESOLVED alone does not qualify; qualification
comes from MISSING_API_CONTRACT = DETERMINATE_YES.
```

## Declarations

```text
no semantic re-extraction
no class change
no Phase-A change
no workload replacement
original funnel records NOT rewritten (kept as history)
revised per-workload records created for every workload with a gate trace
aggregate unchanged: A=6/18, B=11/18, C=1/18, D=0/18
```
