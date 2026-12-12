# REUSABLE-BEHAVIOR-01 — Design packet (draft)

```text
status: DESIGN_PACKET_DRAFT
implementation: NOT AUTHORIZED
```

## 1. Problem statement

ALVA today parameterizes collection behavior only through dedicated binders
(`any` / `all` / `find` / `fold`) and a few fixed builtins (`sort`, queries).
There is no way to pass *user behavior* as an argument: no function type, no
named function reference, no closure.

The friction re-coding nominated three shapes:

```text
custom comparator sort
custom key sort
caller-parameterized collection operations
```

These were `NOT ADJUDICATED` in the original workload set — they were never a
NO-GO, but they also have no replicated evidence since.

## 2. Level ladder (evidence-gated)

```text
Level 0  dedicated binders (any/all/find/fold)           — current baseline
Level 1  named function reference (pass fn name as operand)
Level 2  typed callable parameter: Fn<A,B>
Level 3  non-capturing lambda
Level 4  capturing immutable closure
Level 5  mutable/stateful closure
```

Each level may be opened only if replicated workload pressure requires it.
The most likely stopping point today:

```text
Level 1 + Level 2
```

which may be sufficient for `sort_by`, `map`, `filter`, `group_by` without a
closure system.

## 3. Candidate workload requirements (draft, NOT frozen)

A workload qualifies only if it:

```text
1. independently requires caller-supplied behavior in >= 3 distinct tasks,
   with the same failure shape (NOT per-task one-off friction);
2. is expressible with the current Level-0 surface only awkwardly or with
   duplicated type-specialized code;
3. cannot be absorbed by a fixed library operation (the LIBRARY_GAP escape
   must be ruled out first — this is what BEHAVIORAL-ABSTRACTION-00 found
   for several candidates);
4. carries a measurable cost difference (tokens/ops/churn) that is
   reproducible.
```

## 4. Design sketch (for discussion only, NOT implementation)

If Levels 1+2 are authorized, the smallest surface would be:

```text
Fn<A, B>            — type of a pure callable from A to B
named function ref  — existing top-level fn used as a value

sort_by : vec<T>, Fn<T, i64>      -> vec<T>
map     : vec<T>, Fn<T, U>        -> vec<U>
filter  : vec<T>, Fn<T, bool>     -> vec<T>
group_by: vec<T>, Fn<T, K>        -> map<K, vec<T>>
```

This sketch is provisional and deliberately omits closures, capture, and
higher-order returns until evidence forces them.

## 5. Open questions

```text
Q1  Type identity: is Fn<A,B> structural or nominal? (small core favors
    nominal std type, consistent with the opaque-type question in
    STDLIB-MATURATION-00.)
Q2  Effects: can a callable be effectful, or is it pure-only in v1?
Q3  Are dedicated binders (any/all/find/fold) eventually expressible via
    the callable surface, or do they stay as optimized forms?
Q4  AIR/AEP representation of a callable operand (operand grounding).
```

Nothing in this section authorizes code.
