# SPEC-AVAIL-00 — Phase A v2 Selection Amendment

```text
status:
  PRE_OUTCOME_SELECTION_AMENDMENT

authorization:
  SPEC_AVAIL_PHASE_A_V2_SELECTION_AMENDMENT_AUTHORIZED (protocol owner, 2026-08-24)

trigger:
  prospective Phase-A-v2 candidate metadata exposed two frozen-rule
  underspecifications before any workload was selected or semantically
  unsealed.

semantic bundle contents inspected : NO
obligation extraction begun        : NO
phase-C coding begun               : NO
diagnostic outcomes observed       : NO
compiler/checker modified          : NO
```

Pre-existing records retained: `HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE`
(commit `c885c6b`) is preserved unchanged; this amendment does not rewrite or
delete it. No frozen protocol file (PROTOCOL.md, WORKLOAD-SELECTION.md,
PROTOCOL-FREEZE.md) is modified.

## Normative precedence

```text
frozen protocol text
+ pre-v2 frozen Phase-A execution interpretation
> recovery-only collector implementation detail
```

## Issue A — INTERPRETATION of the pre-existing v1 execution rule

Issue A is resolved as a **clarification** (not an amendment): the
pre-v2 frozen Phase-A execution record already applied a bounded/JUNK title
screen that excludes question-form titles (`scylladb/go-set` was recorded
OUT in v1 for "question-form title"). The mechanical JUNK regex in the
recovery-only collector missed a title whose `?` is not the final
character; that collector detail does not override the recorded execution
rule.

Frozen interpretation:

```text
QUESTION_FORM_SCREEN:

A candidate title is screened out when its task identity is grammatically
interrogative / asks whether something is possible, rather than asserting a
bug, desired behavior, or concrete feature task.

The rule applies regardless of whether the '?' character is the final
character of the raw title string.

URLs or trailing text after the question mark do not convert a question-form
title into an eligible task title.
```

Application:

```text
C07 scylladb/go-set#18
"Possible to do zero allocation for this too? https://..."
-> OUT

S2 = PASS, eligible pool = 10.
```

## Issue B — NEW PROCEDURAL AMENDMENT (S4-TIEBREAK-01)

Issue B is resolved as an explicitly labeled **pre-outcome procedural
amendment**: the frozen S4 rules were under-specified for an overfull
highest task-completeness tier. No substantive ranking criterion is
introduced; the tie-break uses the candidate-source enumeration order that
already existed before the tie was observed.

```text
S4-TIEBREAK-01:

If more candidates remain in the highest task-completeness tier than the
number of remaining selection slots:

1. retain only candidates already satisfying all frozen S4 eligibility
   criteria;
2. preserve the >=3-domain requirement;
3. order tied candidates by the pre-existing candidate-source enumeration
   order used by the verified collector;
4. select the earliest candidates in that order until exactly 6 workloads
   are selected.

No title content beyond the already-frozen completeness tier is used in this
tie-break.
No temporal recency, specification content, checker information, bundle
content, or expected outcome is used.
```

Explicitly NOT used by this amendment:

```text
- semantic bundle contents
- specification richness
- checker capability / checkability
- expected bottleneck or diagnostic outcome
- temporal recency / issue age
- bundle hash ordering
- repository popularity
- new domain-family preferences
```

## Labeling discipline

Issue A is a **clarification** of a pre-v2 recorded execution rule; Issue B
is a genuine **amendment**. The combined record must not be described as a
wholesale "protocol clarification". The original indeterminate execution
record (`HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE`) remains the
historical status of the first mechanical application.
