# EVIDENCE-BASIS — why stdlib-first, and what it does NOT support

## What prior frozen evidence supports

1. **Friction is mostly library surface, not language core.** Previously
   frozen studies found a large share of observed agent friction in library
   capabilities (JSON grammar, URI/JSON Pointer, ECMA-262 regex, string
   ordering, …). That makes "mature the stdlib before adding language
   features" a reasonable engineering priority.

2. **The friction taxonomy distinguishes gap kinds.** Re-coding separates
   `LIBRARY_GAP` / `LANGUAGE_GAP` / `IMPLEMENTATION_GAP` / `UNCLEAR`. JSON
   parsing and string operations are `LIBRARY_GAP`: existing type + fixed
   reusable operations, no new language abstraction required.

3. **Behavioral abstraction pressure was not replicated.** The held-out
   `BEHAVIORAL-ABSTRACTION-00` did not reach its promotion gate (0/4
   qualifying workloads; `HOLD_NO_REPLICATED_BEHAVIORAL_ABSTRACTION_PRESSURE`).
   Many observed "behavioral" frictions can be absorbed by fixed library
   operations. This constrains how far `REUSABLE-BEHAVIOR-01` may go.

## Boundary that must be kept

> These evidence points support the *capability* (JSON as stdlib surface).
> They do **not** automatically support the specific *core representation*
> chosen for it (`Prim::Json`).

The representation question is separate and is tracked in
`JSON-TYPE-ARCHITECTURE-QUESTION.md`. Merging the JSON milestone to `main`
requires resolving that question first.
