# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W17 (REVISED)

```text
workload  : W17
candidate : C22
source    : uber-go/zap#1468
domain    : other
bundle    : phase-a/bundles/C22
hash gate : PASS
class     : C = BOUNDARY_BLOCKED_QUALIFYING (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — P0-2: independent multi-label
            adjudication; "as primary label" removed; no class change
```

## Authoritative semantics (title + body)

```text
title : exp: zapslog / replaceattr support
body  : "Its a request for extending zapslog. Extend to support using
        packages for masking centrally so that using packages like this
        becomes possible https://github.com/m-mizutani/masq"
```

## Candidate atomic obligations

### W17-O1 (VALID, proposed)

```text
statement:
  zapslog should support central attribute masking/replacement so that
  external masking packages (like masq) can be used.

validity:
  VALID. The body asserts a proposed capability change ("Extend to support
  using packages for masking centrally") — a feature request with an
  asserted proposition, not a pure help/implementation inquiry (Rule 2
  does not apply). Rule 6 satisfied at the capability level. The absence
  of any relevant operation/interface/observable integration semantics
  goes beyond "missing implementation detail / exposure mechanism", so
  Rule 5 does not block MISSING_API_CONTRACT.
```

## Gate trace (W17-O1) — independent multi-label adjudication

```text
MISSING_TRIGGER         : NOT_APPLICABLE — API feature; no event trigger.
MISSING_DOMAIN_BOUNDARY : UNRESOLVED — the text does not determine which
                          attributes/loggers fall within the proposed
                          feature, but the frozen evidence is insufficient
                          to decide whether that scope gap is a
                          MISSING_DOMAIN_BOUNDARY ("complete
                          set/boundary of domain cases") or merely a
                          component of the undefined API contract. Do not
                          guess -> UNRESOLVED (frozen unresolved-label
                          adjudication).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_YES — the feature requires
                          externally observable / API-level behavior but
                          the authoritative text determines no relevant
                          operation, interface, precondition, or
                          postcondition contract. The external masq link
                          is an uncaptured external reference
                          (supporting only) and cannot supply the
                          contract.

result: QUALIFIES via MISSING_API_CONTRACT = DETERMINATE_YES.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; at least one obligation is determinately
         qualifying (MISSING_API_CONTRACT = DETERMINATE_YES) -> C

C precedence:
  EXERCISED — C wins even though MISSING_DOMAIN_BOUNDARY is UNRESOLVED.
```

## Multi-label note

```text
Every label was adjudicated independently; no label was skipped because
another label was decisive. Result: one DETERMINATE_YES
(MISSING_API_CONTRACT) + one UNRESOLVED (MISSING_DOMAIN_BOUNDARY) + two
NOT_APPLICABLE. No forced priority.
```
