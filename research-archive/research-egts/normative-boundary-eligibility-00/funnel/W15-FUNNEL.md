# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W15

```text
workload  : W15
candidate : C19
source    : valyala/fasthttp#2198
domain    : API/error semantics
bundle    : phase-a/bundles/C19
hash gate : PASS (issue/body/comments verified before classification)
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED
```

## Authoritative semantics (title + body)

```text
title : Client: add DoContext method for context.Context-aware request
        execution
body  : Detailed feature request. fasthttp lacks DoContext(ctx, req,
        resp), causing no cancellation propagation / no deadline
        inheritance / no metadata attachment. Solution: add DoContext to
        both Client and HostClient with signatures; behavior: return
        ctx.Err() immediately if already cancelled; use ctx deadline
        (respecting existing client timeout); abort during dial/reading/
        writing and return ctx.Err() on cancellation. Alternatives and
        additional context provided.
```

## Candidate atomic obligations

### W15-O1

```text
statement:
  fasthttp Client and HostClient should provide DoContext(ctx, req, resp)
  with context-aware behavior: immediate ctx.Err() if already cancelled;
  deadline propagation respecting existing client timeout; abort of
  in-flight dial/read/write with ctx.Err() on cancellation.

validity:
  VALID (proposed).
  Concrete proposed semantic proposition with signatures and behavior.
  Rule 6 satisfied.
```

## Gate trace (W15-O1)

```text
MISSING_TRIGGER         : NOT DETERMINATE — triggers specified (cancelled
                          context; context deadline; cancellation during
                          dial/read/write).
MISSING_DOMAIN_BOUNDARY : NOT DETERMINATE — domain specified (Client +
                          HostClient; req/resp).
MISSING_STATE_SPACE     : NOT APPLICABLE.
MISSING_API_CONTRACT    : NOT DETERMINATE — signature and behavior fully
                          specified; exact precedence between context
                          deadline and client timeout is implementation
                          detail (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate; none qualifies -> B
```
