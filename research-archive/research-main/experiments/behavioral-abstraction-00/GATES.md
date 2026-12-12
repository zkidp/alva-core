# BEHAVIORAL-ABSTRACTION-00 — Promotion Gate (frozen)

> Rule: evidence first, mechanism design second. No language capability is
> implemented before this gate passes.

## GO_TO_MECHANISM_DESIGN

Passes only if **all** of the following hold:

```text
1. >= 3/4 held-out workloads exhibit qualifying reusable-behavior pressure
   (PROTOCOL.md "Qualifying pressure", conditions 1-5).
2. The qualifying workloads span >= 2 distinct behavior families, such as:
     comparator/order, key extraction, predicate, transformation,
     combination/reduction, routing/selection.
3. At least two qualifying workloads demonstrate reuse pressure at >= 2
   natural sites, rather than a single isolated call.
4. The pressure cannot be resolved by adding only fixed library operations
   while leaving the language's behavioral abstraction boundary unchanged.
```

## HOLD_NO_REPLICATED_BEHAVIORAL_ABSTRACTION_PRESSURE

If any condition fails:

```text
Conclusion: the frozen language does not exhibit replicated cross-domain
reusable-behavior pressure under the frozen workload set.
Compiler modification: NONE.
```

## Decision discipline

- Paper-2 observations never count toward these conditions.
- Thresholds are frozen before workload selection and may not be relaxed
  after evidence is observed.
- `DECISION.md` is produced mechanically from gate facts.
