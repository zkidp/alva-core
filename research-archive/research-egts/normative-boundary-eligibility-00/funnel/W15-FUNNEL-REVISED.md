# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Funnel Classification: W15 (REVISED)

```text
workload  : W15
candidate : C19
source    : valyala/fasthttp#2198
domain    : API/error semantics
bundle    : phase-a/bundles/C19
hash gate : PASS
class     : B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED (unchanged)
revision  : FUNNEL-GATE-STATE-ERRATUM.md — token normalization only;
            no semantic change, no class change
```

## Authoritative semantics (title + body)

```text
title : Client: add DoContext method for context.Context-aware request
        execution
body  : fasthttp lacks DoContext(ctx, req, resp), causing no cancellation
        propagation / no deadline inheritance / no metadata attachment.
        Solution: add DoContext to both Client and HostClient with
        signatures; behavior: return ctx.Err() immediately if already
        cancelled; use ctx deadline (respecting existing client timeout);
        abort during dial/reading/writing and return ctx.Err() on
        cancellation.
```

## Candidate atomic obligations

### W15-O1 (VALID, proposed)

```text
statement:
  fasthttp Client and HostClient should provide DoContext(ctx, req, resp)
  with context-aware behavior: immediate ctx.Err() if already cancelled;
  deadline propagation respecting existing client timeout; abort of
  in-flight dial/read/write with ctx.Err() on cancellation.
```

## Gate trace (W15-O1)

```text
MISSING_TRIGGER         : DETERMINATE_NO — triggers specified (cancelled
                          context; context deadline; cancellation during
                          dial/read/write).
MISSING_DOMAIN_BOUNDARY : DETERMINATE_NO — domain specified (Client +
                          HostClient; req/resp).
MISSING_STATE_SPACE     : NOT_APPLICABLE.
MISSING_API_CONTRACT    : DETERMINATE_NO — signature and behavior fully
                          specified; exact precedence between context
                          deadline and client timeout is implementation
                          detail (Rule 5).

result: DOES NOT QUALIFY.
```

## Decision branch

```text
Step 2 : not triggered.
Step 4 : >= 1 valid obligation; every outcome-changing gate judgment is
         determinate (DETERMINATE_NO / NOT_APPLICABLE); none qualifies
         -> B
```
