# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W3

```text
workload  : W3
candidate : C04
source    : xeipuuv/gojsonschema#292
domain    : validation
bundle    : phase-a/bundles/C04
hash gate : PASS (issue/body/comments verified before classification)
class     : A = NO_VALID_SEMANTIC_OBLIGATION
```

## Authoritative semantics (title + body)

```text
title : gojsonschema.Compile() is not thread safe
body  : Invoking gojsonschema.Compile() from multiple threads produced a
        panic: "fatal error: concurrent map read and map write", with a
        goroutine stack. No expected behavior, requirement, or proposed
        change is stated.
```

## Candidate atomic obligations

### W3-O1

```text
statement:
  Compile() must be thread-safe.

validity:
  INVALID.
  Rule 1: the title/body describe current behavior (not thread safe;
  concurrent map panic) and supply NO required replacement behavior.
  Inferring "must be thread-safe" from the observation violates the
  guess/invent prohibition; this is the pinned W1 pattern from
  NORMATIVE-BOUNDARY-REPLICATION-00 Phase-B erratum.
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
