# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W2

```text
workload  : W2
candidate : C02
source    : mailru/easyjson#296
domain    : serialization/parsing
bundle    : phase-a/bundles/C02
hash gate : PASS (issue/body/comments verified before classification)
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED
```

## Authoritative semantics (title + body)

```text
title : code generator pretends to allow use of embedded structs with
        custom marshaler/unmarshaler
body  : When the type of an embedded anonymous struct has a custom
        marshal/unmarshal method, easyjson currently ignores the custom
        marshaler and generates field-based code. The author argues this
        cannot work as intended and "should be treated as an error
        condition; easyjson should refuse to generate code for B in this
        scenario (that is, specifically when the type of an embedded
        anonymous struct is known to have a custom marshal/unmarshal
        method)." Silent generation is "guaranteed to produce wrong
        results from the developer's point of view".
```

## Candidate atomic obligations

### W2-O1

```text
statement:
  easyjson must refuse to generate code (report an error condition) for a
  struct B that embeds an anonymous struct A whose type has a custom
  marshal/unmarshal method, instead of silently generating field-based
  code that ignores the custom marshaler.

validity:
  VALID.
  The body asserts the required behavior explicitly ("should be treated as
  an error condition; easyjson should refuse to generate code..."). Rule 6
  satisfied; no outcome invented.
```

### W2-O2 (considered, rejected)

```text
statement:
  easyjson should make embedded custom-marshaler composition "work".

validity:
  INVALID. The author explicitly states "there's no way this could
  possibly work as intended"; no such behavior is asserted as required.
```

## Gate trace (W2-O1)

```text
MISSING_TRIGGER         : NOT DETERMINATE — trigger specified (embedded
                          anonymous struct whose type has a custom
                          marshal/unmarshal method).
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE — domain specified (code
                          generation for B with embedded A having a custom
                          marshaler).
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : NOT DETERMINATE — required behavior specified
                          (refuse/error); exact error message/mechanism is
                          implementation detail (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate; none qualifies -> B
```
