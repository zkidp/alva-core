# JSV-L3 — Friction Log (frozen)

> Status: COMPLETE · baseline alva-core `f54155f` (bin `alva-v0.14.1-rfc0008`).
> Final run: **582 / 582 PASS** (L1 ∪ L2 ∪ composition denominator,
> pre-registered; boolean subschemas inside composition included).

## L3-P1 — COMPOSITION stays small (positive evidence)

Each composition keyword needs exactly **one** recursive `valid` call:

```text
allOf   1  (all  sub ...)  early-false preserved
anyOf   1  (any  sub ...)  early-true preserved
oneOf   1  via count_valid count-fold (i64 accumulator, == 1)
not     1  single evaluation
if      1  condition evaluated once (let cond ...); then/else 1 each
```

Composition adds exactly **1 helper fn** (`count_valid`) and **1 manual count
fold** to the validator. No non-linear vocabulary growth; `all`/`any`
short-circuit is inherited. `if` uses one `let` binding so the condition is
never evaluated twice (no semantic duplication).

## L3-P2 — Result/predicate composition (NEW WATCH)

`validate` returns `Result<bool,string>`; predicate contexts require the
`valid()` unwrap wrapper. L2 had 4 call sites; L3 has 12 total, 8 inside
any/all/fold predicates. Growth is linear with keyword count, but the
`is-ok + unwrap` wrapper is now a standing pattern worth watching through
01B (policy/event aggregation).

## L3-P3 — oneOf needs manual exactly-one counting

No `count_where` primitive: `oneOf` uses a `fold` with an i64 accumulator
(conditional increment) and `== 1`. Single occurrence — WATCH, do not design
new vocabulary until 01B Policy counting / Event aggregation replicate it.

## L3-P4 — control flow depth

Max nested `if` = 7, max nested `fold` = 3 (in `uniqueItems` pair loop,
carried from L2). Composition itself stays flat (max 3 nested ifs in kw_if).

## L3-P5 — ADT burden is stable per value (key finding)

```text
L1  4432 irrelevant inits / 1164 values = 3.808 / value
L2 11361 / 2952                         = 3.847 / value
L3 16472 / 4273                         = 3.855 / value
```

The representation cost is per-value, not per-fixture: every JSON value pays
~3.8 irrelevant-field initializations regardless of workload size.

## Validator bugs fixed during authoring (not language evidence)

```text
- generated validate chain had one unclosed paren (let not closed before err)
- if-then-else requires exactly 3 operands (parser contract)
```

## Running total (L1 + L2 + L3)

```text
ADT_PRESSURE            STRONG, stable ~3.85/value (L3-P5)
COLLECTION_PRESSURE     uniqueItems O(n^2) pair fold (L2-P1) + oneOf count fold (L3-P3)
RESULT/PREDICATE        NEW WATCH: valid() 12 call sites, 8 in predicates (L3-P2)
STRUCTURAL_PRESSURE     positional index folds (L2-P3, carried)
STRING_SEMANTICS        1 (L1-P5, carried)
NUMERIC_SEMANTICS       1 (L1-P6, carried)
LIBRARY_GAP (JSON parse) 1 (L1-P2, carried)
COMPILER_BUG            0
```
