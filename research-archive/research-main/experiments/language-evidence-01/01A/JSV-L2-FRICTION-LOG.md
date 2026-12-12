# JSV-L2 — Friction Log (frozen)

> Status: COMPLETE · baseline alva-core `f54155f` (bin `alva-v0.14.1-rfc0008`).
> Final run: **434 / 434 PASS** (L1 ∪ L2 structural denominator, pre-registered).

## L2-P1 — COLLECTION: uniqueItems = manual O(n²) pair loop

`uniqueItems` requires pairwise inequality of all elements. No pairwise/zip
primitive exists, so a nested index `fold` pair loop is needed:

```text
unique_check(arr, n):
  fold i in 0..n:
    fold j in i+1..n:
      not (json_eq arr[i] arr[j])
```

Deep equality itself is `json_eq` (from L1). The nested loop is the first real
manual query-algebra pressure at L2; `contains/any/all/find` remain sufficient
everywhere else (contains uses `any` + recursive `valid` directly).

## L2-P2 — ADT: subschema recursion needs a Result-unwrap wrapper

`validate` returns `Result<bool, string>` (L1 design for error classification).
Inside `any`/`all` predicates, a bool is required, so a `valid(schema, data)`
helper (is-ok + unwrap) is needed at 4 call sites. Plain fn recursion works.

## L2-P3 — STRUCTURAL: positional application needs index folds

`items` (with prefix offset) and `prefixItems` apply subschemas positionally:
index `fold` loops over `range(offset, len)` / `range(0, min(n, npre))`.
5 index folds total across the validator.

## L2-P4 — MANIFEST: schema-position key collection

The L1 naive "collect all keys recursively" rule counts property names as
keywords (e.g. a property named `$ref` or `type`), which zeroes the L2
denominator. L2 uses schema-position collection (top-level + standard
subschema containers); property names are not keywords. Pre-registered in
`JSV-L2-MANIFEST.json` before the validator was written.

## L2-P5 — HARNESS: AST-node guard raised (not a language change)

Generated L2 fixtures (504KB, 2952 JSON values) exceed the default 100k
AST-node parse guard (every atom counts as a node). The frozen compiler
exposes `ALVA_MAX_AST_NODES` (documented harness knob); set to 2,000,000 for
the run. Language semantics untouched; source/verbosity pressure unchanged.

## Validator bugs found and fixed during authoring (not language evidence)

```text
- (call contains vec) used for a vec (map-only) -> tag form (contains vec elem)
- uniqueItems:false treated as uniqueness required -> value-based dispatch
```

## Running total (L1 + L2)

```text
ADT_PRESSURE            STRONG (L1 4432 / L2 11361 irrelevant inits)
COLLECTION_PRESSURE     uniqueItems O(n^2) manual pair loop (L2-P1)
STRUCTURAL_PRESSURE     positional index folds (L2-P3)
STRING_SEMANTICS        1 (L1-P5, carried)
NUMERIC_SEMANTICS       1 (L1-P6, carried)
LIBRARY_GAP (JSON parse) 1 (L1-P2, carried)
COMPILER_BUG            0
```
