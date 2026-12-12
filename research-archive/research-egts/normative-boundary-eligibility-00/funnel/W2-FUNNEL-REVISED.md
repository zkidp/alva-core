# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W2 (REVISED)

```text
workload  : W2
candidate : C02
source    : mailru/easyjson#296
domain    : serialization/parsing
bundle    : phase-a/bundles/C02
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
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
        method)."
```

## Candidate atomic obligations

### W2-O1 (VALID)

```text
statement:
  easyjson must refuse to generate code (report an error condition) for a
  struct B that embeds an anonymous struct A whose type has a custom
  marshal/unmarshal method, instead of silently generating field-based
  code that ignores the custom marshaler.
```

### W2-O2 (INVALID)

```text
statement: easyjson should make embedded custom-marshaler composition
           "work".
reason   : author explicitly states this cannot work; not asserted.
```

## Gate trace (W2-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — trigger specified (embedded
                          anonymous struct whose type has a custom
                          marshal/unmarshal method).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — domain specified (code
                          generation for B with embedded A having a custom
                          marshaler).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — required behavior specified
                          (refuse/error); exact error message/mechanism is
                          implementation detail (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
