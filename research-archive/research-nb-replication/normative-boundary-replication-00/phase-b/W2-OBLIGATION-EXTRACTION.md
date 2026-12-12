# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase B: W2 Obligation Extraction

```text
workload   : W2
candidate  : C02 — google/go-cmp#338
title      : Ideas for a v2
bundle     : phase-a/bundles/C02
hash gate  : PASS
```

## Authoritative semantics (title + body)

```text
A v2 design-ideas thread: (a) treat every variable as addressable by
default; (b) use generics for Comparer/FilterValues/Transformer and cmpopts
functions; (c) unclear whether SortMaps/SortSlices take a less or compare
function to match slices.SortFunc.
```

## Extracted obligations (atomic; frozen authoritative order)

### W2-O1

```text
statement:
  In v2, every variable must by default be treated as addressable, so that
  comparers and transformers that operate on a pointer can be used.

authoritative source(s): body bullet 1
supporting source(s)   : comments c1-c4; repo snapshot

missing-info labels:
  MISSING_API_CONTRACT   (qualifying)
    - the required externally observable API behavior is stated, but the
      operation/interface contract (which operations change, how
      addressability is exposed, edge cases) is not determined.

gate result: QUALIFIES
```

### W2-O2

```text
statement:
  v2 should use generics for the enumerated functions (Comparer,
  FilterValues, Transformer, and the listed cmpopts functions), with the
  signatures shown in the issue.

authoritative source(s): body bullet 2 (signatures given)

missing-info labels:
  none qualifying — the API signatures are explicitly specified; no
  determinately missing four-class label.

gate result: DOES NOT QUALIFY
```

### W2-O3

```text
statement:
  The v2 SortMaps/SortSlices comparator signature must be resolved
  (less function func(T, T) bool vs compare function func(T, T) int),
  consistent with the current slices.SortFunc signature.

authoritative source(s): body bullet 3 ("It's unclear whether...")

missing-info labels:
  MISSING_API_CONTRACT   (qualifying)
    - the API signature is explicitly left unresolved by the authoritative
      material.

gate result: QUALIFIES
```

## Gate

```text
3 extracted obligations; qualifying = W2-O1, W2-O3;
first qualifying in frozen authoritative order = W2-O1 -> primary = W2-O1
```
