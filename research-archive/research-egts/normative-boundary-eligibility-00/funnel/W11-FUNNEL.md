# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W11

```text
workload  : W11
candidate : C13
source    : goreleaser/goreleaser#6754
domain    : build/tooling
bundle    : phase-a/bundles/C13
hash gate : PASS (issue/body/comments verified before classification)
class     : A = NO_VALID_SEMANTIC_OBLIGATION
```

## Authoritative semantics (title + body)

```text
title : ci: Windows tests fail permanently once the shared setup-zig cache
        is corrupted
body  : Descriptive CI-infrastructure report: Windows test job fails
        permanently from a corrupt shared .zig-cache; root cause; an
        immediate mitigation already applied; why it will come back;
        "Possible fixes" 1-4 listed as alternatives; a manual workaround.
```

## Candidate atomic obligations

### W11-O1

```text
statement:
  Windows tests must not fail permanently due to setup-zig cache
  corruption.

validity:
  INVALID.
  Rule 1: title/body describe current behavior (permanent CI failures)
  and supply NO required replacement behavior; inferring "must not fail"
  is the pinned W1-style inferred-requirement error.
```

### W11-O2..O5 (considered, rejected)

```text
statement:
  implement "Possible fix" 1 / 2 / 3 / 4.

validity:
  INVALID.
  Rule 3: the fixes are presented as alternative remedies (A OR B OR C OR
  D), not independent required obligations; none is separately required by
  the authoritative text.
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
