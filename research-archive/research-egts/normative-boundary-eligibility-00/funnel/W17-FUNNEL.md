# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W17

```text
workload  : W17
candidate : C22
source    : uber-go/zap#1468
domain    : other
bundle    : phase-a/bundles/C22
hash gate : PASS (issue/body/comments verified before classification)
class     : C = BOUNDARY_BLOCKED_QUALIFYING
```

## Authoritative semantics (title + body)

```text
title : exp: zapslog / replaceattr support
body  : "Its a request for extending zapslog. Extend to support using
        packages for masking centrally so that using packages like this
        becomes possible https://github.com/m-mizutani/masq"
```

## Candidate atomic obligations

### W17-O1

```text
statement:
  zapslog should support central attribute masking/replacement so that
  external masking packages (like masq) can be used.

validity:
  VALID (proposed).
  The body asserts a proposed capability change ("Extend to support using
  packages for masking centrally"). This is a feature request with an
  asserted proposition, not a help/implementation inquiry (Rule 2 does not
  apply); Rule 6 satisfied at the capability level.
```

## Gate trace (W17-O1)

```text
MISSING_TRIGGER         : NOT APPLICABLE (API feature; no event trigger).
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE as primary label — scope
                          (which attributes / which loggers) is
                          unspecified but the decisive gap is below.
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE — the authoritative text specifies
                          no API shape, hook, integration point, or
                          behavior semantics for the proposed masking /
                          replacement feature. The external masq package
                          is an uncaptured external reference (supporting
                          only) and cannot supply the contract.

result: QUALIFIES (MISSING_API_CONTRACT).
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; at least one obligation is determinately
         qualifying -> C
```

## Judgment note

```text
Closest judgment call in this sample. Alternative reading (A: the body is
only "a request", too thin for a valid obligation) was rejected: the body
asserts the capability to be added, unlike a pure help request (afero#246
pattern). The contract of that capability is absent from authoritative
text, so MISSING_API_CONTRACT is determinately assigned. If a future
review reads the proposition as insufficiently asserted, the correction
would move W17 to A (not to B/D).
```
