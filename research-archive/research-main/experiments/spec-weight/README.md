# SPEC-WEIGHT — Making Declared Specifications Load-Bearing

> Research line status (2026-08-22): **Phase 0/1 complete** — governance
> frozen, contract baseline audited, nominal mechanism verified, protocol
> drafted. **No compiler semantics changed.** Implementation is gated on a
> SPEC-WEIGHT-00 GO decision.

## Why this line exists

The historical evidence chain shows a shift in the dominant residual failure
profile across experiments:

```text
FORMAL-72 → RFC-0005..0008 (+ Layer A) → CONFIRMATORY-01
```

CONFIRMATORY-01 observed that the dominant residual profile moved toward
semantic integration / post-mutation correctness failures. A recurring
hypothesis is that some of those residuals sit where a **declared
`pre`/`post`/`inv` specification already contradicts the implementation but
the checker does not reject it** — i.e., declared specifications are not yet
load-bearing.

This line tests that hypothesis **as an evidence question first**: how many
historical residuals are (a) pre-existing-contract-addressable and (b) inside
a restricted, decidable fragment? Only a GO on SPEC-WEIGHT-00 permits
implementing *restricted contract discharge* (a three-valued
PROVED / REFUTED / UNKNOWN checker layer, **UNKNOWN never rejects**).

## Historical claims discipline

Historical failures generate **hypotheses only**. We may report an
*observed shift in the dominant residual failure profile*; we may not claim a
causal migration until an intervention is actually tested.

## Files

```text
spec-weight/
  README.md                    this file
  GOVERNANCE.md                frozen rules for the whole line
  CONTRACT-BASELINE.md         Phase 1 audit: pre/post/inv pipeline, runtime,
                               hashing, diagnostics, AEP, tests
  EXISTING-MECHANISMS.md       pre-gate expressibility checks (newtype,
                               payload variants)
  SPEC-WEIGHT-00-PROTOCOL.md   Phase 3 GO/NO-GO protocol (addressability +
                               density), with predeclared HOLD paths
```

## Gate summary

- SPEC-WEIGHT-00 = **GO** → open `codex/spec-discharge-v1` (restricted
  contract discharge, V1A first: call-site precondition contradiction).
- SPEC-WEIGHT-00 = **HOLD** (recurrence / compiler-owned information /
  pre-existing specification / density ceiling) → no compiler change; the
  conclusion and the future research question are already written in the
  protocol.
