# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W7

```text
workload  : W7
candidate : C09
source    : araddon/dateparse#166
domain    : date-time
bundle    : phase-a/bundles/C09
hash gate : PASS (issue/body/comments verified before classification)
class     : A = NO_VALID_SEMANTIC_OBLIGATION
```

## Authoritative semantics (title + body)

```text
title : Missing time format - "01-02-2006 15:04:05"
body  : "The ParseAny doesn't support "01-02-2006 15:04:05" format."
```

## Candidate atomic obligations

### W7-O1

```text
statement:
  ParseAny must support parsing the format "01-02-2006 15:04:05".

validity:
  INVALID.
  Rule 1: title/body describe a current-behavior gap ("doesn't support")
  and supply NO required replacement behavior. Inferring "must support"
  from the descriptive gap is the pinned W1-style inferred-requirement
  error (mapstructure#249 pattern: "not decoded" cannot imply "must
  decode").
```

## Gate trace

```text
no valid obligation to gate.
unresolved candidates: NONE — determinable without guessing.
```

## Decision branch

```text
Step 2 : not triggered (determinable).
Step 3 : zero valid obligations, no unresolved candidate -> A
```
