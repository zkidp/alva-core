# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W8 (REVISED)

```text
workload  : W8
candidate : C10
source    : adhocore/gronx#67
domain    : date-time
bundle    : phase-a/bundles/C10
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : Environment variable references in tasker file
body  : "Being able to do something like:
        $SCHEDULE docker-image-cleanup $TARGET_REPOS
        Would be great. Right now i need a start.sh workaround: [link]"
```

## Candidate atomic obligations

### W8-O1 (VALID, proposed)

```text
statement:
  gronx tasker files should support environment variable references in
  schedule/command lines (e.g., $SCHEDULE in the schedule position and
  $TARGET_REPOS in the command position), expanded from the runtime
  environment.
```

## Gate trace (W8-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — trigger shown by example
                          (env-var reference tokens in tasker file lines).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — affected positions shown by
                          the example (schedule + command/args).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — proposed capability stated
                          with example; exact expansion rules, quoting and
                          undefined-variable behavior are unspecified
                          edge cases (Rule 5), not a determinately missing
                          contract.

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
