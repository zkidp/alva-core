# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W4 (REVISED)

```text
workload  : W4
candidate : C05
source    : santhosh-tekuri/jsonschema#261
domain    : validation
bundle    : phase-a/bundles/C05
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : santhosh-tekuri jsonschema converts oversized JSON numbers to
        unbounded big.Rat values during validation
body  : Vulnerability report (root cause, PoC, impact) whose in-body
        "Suggested fix" proposes maxJSONNumberLength = 10000 and an
        InvalidJsonValue error for longer numeric tokens.
```

## Candidate atomic obligations

### W4-O1 (VALID, proposed)

```text
statement:
  Validation of numeric instances should reject numeric tokens exceeding a
  bounded length (proposed: maxJSONNumberLength = 10000) with an
  InvalidJsonValue error, instead of converting oversized tokens to
  unbounded big.Rat values during numeric keyword checks.

validity note:
  Rule 4 modality preserved (proposed/suggested); the in-body suggested
  fix is authoritative text supplying a proposed contract, so no
  requirement was inferred (distinct from W3/W6/W7).
```

## Gate trace (W4-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — trigger specified (numeric
                          token length beyond the proposed bound during
                          numeric validation with numeric keywords).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — boundary specified in the
                          proposed contract (maxJSONNumberLength = 10000;
                          numeric validation path).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — proposed contract specified
                          (reject with InvalidJsonValue).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
