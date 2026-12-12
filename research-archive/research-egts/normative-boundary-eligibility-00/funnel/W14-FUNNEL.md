# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W14

```text
workload  : W14
candidate : C17
source    : kelseyhightower/envconfig#223
domain    : configuration
bundle    : phase-a/bundles/C17
hash gate : PASS (issue/body/comments verified before classification)
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED
```

## Authoritative semantics (title + body)

```text
title : Support for separating the names of nested structs with a double
        underscore
body  : envconfig should support env var names like
        MYAPP__DATABASE__USER_NAME (vs MYAPP_DATABASE_USERNAME /
        MYAPP_DATABASE_USER_NAME). "Of course it would be opt-in and the
        default behavior would not change, to preserve backwards
        compatibility." Works well with issue #190; author willing to
        contribute a PR.
```

## Candidate atomic obligations

### W14-O1

```text
statement:
  envconfig should support an opt-in mode in which nested struct field
  names are separated by double underscores (e.g.,
  MYAPP__DATABASE__USER_NAME), with default naming behavior unchanged for
  backwards compatibility.

validity:
  VALID (proposed).
  Concrete proposed semantic proposition with an example and an explicit
  opt-in/default-preservation condition. Rule 6 satisfied.
```

## Gate trace (W14-O1)

```text
MISSING_TRIGGER         : NOT DETERMINATE — opt-in condition specified
                          (opt-in mode; default unchanged).
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE — mapping specified by example
                          (double-underscore separators for nested
                          structs).
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : NOT DETERMINATE — proposed behavior specified;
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
         determinate; none qualifies -> B
```
