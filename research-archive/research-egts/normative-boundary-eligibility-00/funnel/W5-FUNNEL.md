# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W5

```text
workload  : W5
candidate : C07
source    : caddyserver/certmagic#365
domain    : security/privacy
bundle    : phase-a/bundles/C07
hash gate : PASS (issue/body/comments verified before classification)
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED
```

## Authoritative semantics (title + body)

```text
title : Add more standardized error definitions
body  : "It would be nice to have some predefined errors like:
        ErrNoCertAvailable = errors.New("no certificate available");
        ErrSomethingWrong = errors.New("..."); // TBD." So client code can
        check with errors.Is(err, certmagic.ErrNoCertAvailable). The
        certificate-selection logic is "tricky" and checking particular
        errors would be "really helpful". Points to handshake.go#L404.
```

## Candidate atomic obligations

### W5-O1

```text
statement:
  certmagic should expose a predefined sentinel error ErrNoCertAvailable
  for the "no certificate available" case, so client code can check the
  specific error with errors.Is.

validity:
  VALID (proposed).
  Concrete proposed semantic proposition (name, message, purpose,
  checkability). Rule 6 satisfied.
```

### W5-O2 (considered, rejected)

```text
statement:
  certmagic should expose an unspecified set of "more standardized
  errors".

validity:
  INVALID. The additional errors are explicit placeholders
  (ErrSomethingWrong = errors.New("..."), "// TBD") — no asserted
  proposition content (Rule 6 "sufficiently"); Rule 4 preserves the
  provisional/TBD modality. Not used to invent a fuller error API.
```

## Gate trace (W5-O1)

```text
MISSING_TRIGGER         : NOT DETERMINATE — condition named ("no
                          certificate available").
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE — concrete error + purpose
                          specified; remaining errors are explicitly TBD
                          (unasserted scope, not a missing component of
                          the asserted core).
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : NOT DETERMINATE — contract specified (sentinel
                          error, errors.Is-compatible).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate; none qualifies -> B
```
