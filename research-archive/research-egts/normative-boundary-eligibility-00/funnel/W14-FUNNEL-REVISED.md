# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W14 (REVISED)

```text
workload  : W14
candidate : C17
source    : kelseyhightower/envconfig#223
domain    : configuration
bundle    : phase-a/bundles/C17
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : Support for separating the names of nested structs with a double
        underscore
body  : envconfig should support env var names like
        MYAPP__DATABASE__USER_NAME (vs MYAPP_DATABASE_USERNAME /
        MYAPP_DATABASE_USER_NAME). "Of course it would be opt-in and the
        default behavior would not change, to preserve backwards
        compatibility." Works well with issue #190.
```

## Candidate atomic obligations

### W14-O1 (VALID, proposed)

```text
statement:
  envconfig should support an opt-in mode in which nested struct field
  names are separated by double underscores (e.g.,
  MYAPP__DATABASE__USER_NAME), with default naming behavior unchanged for
  backwards compatibility.
```

## Gate trace (W14-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — opt-in condition specified
                          (opt-in mode; default unchanged).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — mapping specified by example
                          (double-underscore separators for nested
                          structs).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — proposed behavior specified;
                          the opt-in mechanism is an exposure mechanism
                          (Rule 5); split_words interaction (#190) is
                          referenced context, not a determinately missing
                          component of the asserted core.

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
