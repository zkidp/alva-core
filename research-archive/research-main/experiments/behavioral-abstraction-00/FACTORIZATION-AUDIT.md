# BEHAVIORAL-ABSTRACTION-00 — Factorization Audit rubric (frozen)

> Per-workload, per-observation coding rubric. Implementation duplication
> alone is NEVER evidence. A pressure observation counts only when the
> operation skeleton cannot be factored so that caller-selected behavior
> varies independently using existing frozen-language mechanisms.

## Mandatory fields for every qualifying observation

```text
Observed workaround
Behavior family
Operation skeleton
Caller-selected variation
Natural reuse sites
Existing mechanism attempted:
  named helper
  Any/All/Find
  Fold
  natural sort
  manual factoring
  FFI
Best alternative under frozen language
Why the operation skeleton still cannot be parameterized
Fixed-library-only resolution possible? YES / NO
QUALIFIES / DOES_NOT_QUALIFY
```

## Coding rules

```text
1. Duplication alone is not evidence.
2. A counted observation must demonstrate that, even after reasonable
   factoring into ordinary named helpers (and Any/All/Find, Fold, natural
   sort, manual in-language factoring, or FFI), the duplication or
   specialization still originates from the operation's inability to accept
   caller-selected behavior.
3. If a fixed library operation (added without changing the language's
   behavioral-abstraction boundary) resolves the observation, it is
   DOES_NOT_QUALIFY.
4. Every judgment cites concrete implementation evidence from the frozen
   workload implementation (file/function + behavior).
5. The rubric is applied per workload, then aggregated mechanically into
   GATES.md conditions (>= 3/4; >= 2 behavior families; >= 2 workloads with
   >= 2 natural reuse sites; no fixed-library-only resolution).
```
