# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W13 (REVISED)

```text
workload  : W13
candidate : C16
source    : alexflint/go-arg#297
domain    : configuration
bundle    : phase-a/bundles/C16
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : Don't force -h to help
body  : Many CLIs use -h for something other than help; it would be nice
        to not have it forced to be a help flag. "--help meaning help" is
        fine, but the author wants -h usable for a user-defined flag
        (often "human" / "human-readable").
```

## Candidate atomic obligations

### W13-O1 (VALID, proposed)

```text
statement:
  go-arg should not force -h to mean help; users should be able to bind -h
  to their own flag, while --help remains help.
```

## Gate trace (W13-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — condition specified (user
                          binds -h to a user flag; -h not reserved for
                          help).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — scope specified (-h vs
                          --help).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — proposed behavior specified;
                          the opt-out mechanism is an exposure mechanism
                          whose absence does not establish
                          MISSING_API_CONTRACT (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
