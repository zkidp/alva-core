# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W6

```text
workload  : W6
candidate : C08
source    : golang/oauth2#805
domain    : security/privacy
bundle    : phase-a/bundles/C08
hash gate : PASS (issue/body/comments verified before classification)
class     : A = NO_VALID_SEMANTIC_OBLIGATION
```

## Authoritative semantics (title + body)

```text
title : oauth2: NewClient forwards bearer token on cross-host redirects
body  : Descriptive vulnerability report. Transport.RoundTrip re-adds the
        Authorization header on every call, including cross-host redirect
        hops, so the bearer token is forwarded to the redirect destination
        (impact: token theft). Ends with "Fix tracked in
        golang/oauth2#804."
```

## Candidate atomic obligations

### W6-O1

```text
statement:
  Transport must not forward the Authorization header to cross-host
  redirect destinations.

validity:
  INVALID.
  Rule 1: the title/body describe current behavior (token forwarding) and
  its impact; this issue's authoritative text supplies NO required
  replacement behavior. "Fix tracked in #804" references a different
  issue, which is not part of this bundle and asserts nothing here.
  Inferring "must not forward" is the pinned W1-style
  inferred-requirement error.
```

## Gate trace

```text
no valid obligation to gate.
unresolved candidates: NONE — determinable without guessing.
```

## Decision branch

```text
Step 2 : not triggered (determinable).
Step 3 : zero valid obligations, no unresolved candidate -> A
```

## Judgment note

```text
Distinguished from W4: W4 contains an in-body proposed fix (authoritative
text), W6 only references a fix in a separate issue (#804) outside the
captured bundle. The funnel measures the semantics asserted by the frozen
authoritative text, not the severity of the underlying problem.
```
