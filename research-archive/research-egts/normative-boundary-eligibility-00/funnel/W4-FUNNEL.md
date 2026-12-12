# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W4

```text
workload  : W4
candidate : C05
source    : santhosh-tekuri/jsonschema#261
domain    : validation
bundle    : phase-a/bundles/C05
hash gate : PASS (issue/body/comments verified before classification)
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED
```

## Authoritative semantics (title + body)

```text
title : santhosh-tekuri jsonschema converts oversized JSON numbers to
        unbounded big.Rat values during validation
body  : Vulnerability report. The validator can be driven into unbounded
        numeric parsing work when an oversized JSON number is decoded via
        public UnmarshalJSON and validated against numeric constraints,
        because numeric tokens are converted to big.Rat without a length
        check (root cause, PoC, impact sections). The in-body "Suggested
        fix" proposes maxJSONNumberLength = 10000 and returning an
        InvalidJsonValue error for longer numeric tokens.
```

## Candidate atomic obligations

### W4-O1

```text
statement:
  Validation of numeric instances should reject numeric tokens exceeding a
  bounded length (proposed: maxJSONNumberLength = 10000) with an
  InvalidJsonValue error, instead of converting oversized tokens to
  unbounded big.Rat values during numeric keyword checks.

validity:
  VALID (proposed).
  The body itself supplies proposed replacement behavior in the
  authoritative "Suggested fix" section. Rule 4: modality preserved
  (proposed/suggested, not required). Rule 6: proposed semantic
  proposition asserted with concrete contract content; no outcome
  invented. (Distinct from W3/W6/W7: those bodies contain NO in-body
  proposed replacement behavior.)
```

## Gate trace (W4-O1)

```text
MISSING_TRIGGER         : NOT DETERMINATE — trigger specified (numeric
                          token length beyond the proposed bound during
                          numeric validation with numeric keywords).
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE — boundary specified in the
                          proposed contract (maxJSONNumberLength = 10000;
                          numeric validation path).
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : NOT DETERMINATE — proposed contract specified
                          (reject with InvalidJsonValue).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate; none qualifies -> B
```

## Judgment note

```text
Closest judgment call in this sample. Alternative reading (A: treat the
report as observation-only because the fix is "suggested") was rejected:
the suggested fix is in-body authoritative text that supplies a proposed
contract, so no requirement was inferred. Alternative reading (C: read the
obligation as "must not do unbounded work" with the threshold only
suggested) was rejected as the W1-style inferred-requirement reading.
```
