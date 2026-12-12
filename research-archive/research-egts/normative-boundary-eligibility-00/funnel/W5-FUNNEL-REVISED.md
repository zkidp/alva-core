# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W5 (REVISED)

```text
workload  : W5
candidate : C07
source    : caddyserver/certmagic#365
domain    : security/privacy
bundle    : phase-a/bundles/C07
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : Add more standardized error definitions
body  : "It would be nice to have some predefined errors like:
        ErrNoCertAvailable = errors.New("no certificate available");
        ErrSomethingWrong = errors.New("..."); // TBD." So client code can
        check with errors.Is(err, certmagic.ErrNoCertAvailable).
```

## Candidate atomic obligations

### W5-O1 (VALID, proposed)

```text
statement:
  certmagic should expose a predefined sentinel error ErrNoCertAvailable
  for the "no certificate available" case, so client code can check the
  specific error with errors.Is.
```

### W5-O2 (INVALID)

```text
statement: certmagic should expose an unspecified set of "more
           standardized errors".
reason   : explicit placeholders ("...", "// TBD") — no asserted
           proposition content (Rule 6); provisional modality preserved
           (Rule 4); not used to invent a fuller error API.
```

## Gate trace (W5-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — condition named ("no
                          certificate available").
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — concrete error + purpose
                          specified; remaining errors are explicitly TBD
                          (unasserted scope, not a missing component of
                          the asserted core).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — contract specified (sentinel
                          error, errors.Is-compatible).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
