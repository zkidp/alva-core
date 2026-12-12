# NORMATIVE-BOUNDARY-REPLICATION-00 — W2 Obligation Extraction (Revised)

```text
workload   : W2
candidate  : C02 — google/go-cmp#338
title      : Ideas for a v2
hash gate  : PASS
```

## Extracted obligations (revised; conditional v2 modality preserved)

### W2-O1

```text
statement:
  IF a v2 is undertaken/considered, every variable should by default be
  treated as addressable, so that comparers and transformers that operate
  on a pointer can be used.

missing-info labels:
  none qualifying — the core semantic change is given; implementation /
  exposure / edge-case detail does not establish a determinately missing
  API contract.

gate result: DOES NOT QUALIFY
```

### W2-O2

```text
statement:
  IF a v2 is undertaken/considered, generics should be used for the
  enumerated functions with the signatures shown in the issue.

missing-info labels:
  none qualifying (signatures specified).

gate result: DOES NOT QUALIFY
```

### W2-O3

```text
statement:
  IF a v2 is undertaken/considered, the SortMaps/SortSlices comparator
  signature must be resolved (less func(T, T) bool vs compare
  func(T, T) int), consistent with slices.SortFunc.

missing-info labels:
  MISSING_API_CONTRACT   (qualifying)
    - the authoritative body explicitly leaves the API contract
      unresolved ("It's unclear whether...").

gate result: QUALIFIES
```

## Gate

```text
3 extracted obligations; qualifying = W2-O3;
first qualifying in frozen authoritative order = W2-O3 -> primary = W2-O3
```
