# LANGUAGE-EVIDENCE-01A — JSV-L2 Report (frozen)

> Status: COMPLETE · zero agent / zero model token · baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7)

## 1. Run matrix

| status | count |
| --- | --- |
| PASS | 434 |
| FAIL_SEMANTICS | 0 |
| BLOCKED_LANGUAGE | 0 |
| BLOCKED_COMPILER_BUG | 0 |
| HARNESS_ERROR | 0 |

### Per file

| file | PASS | FAIL_SEMANTICS | other |
| --- | --- | --- | --- |
| additionalProperties.json | 7 | 0 | 0 |
| const.json | 50 | 0 | 0 |
| contains.json | 19 | 0 | 0 |
| enum.json | 51 | 0 | 0 |
| exclusiveMaximum.json | 4 | 0 | 0 |
| exclusiveMinimum.json | 4 | 0 | 0 |
| items.json | 21 | 0 | 0 |
| maxItems.json | 6 | 0 | 0 |
| maxLength.json | 7 | 0 | 0 |
| maxProperties.json | 10 | 0 | 0 |
| maximum.json | 8 | 0 | 0 |
| minItems.json | 6 | 0 | 0 |
| minLength.json | 7 | 0 | 0 |
| minProperties.json | 10 | 0 | 0 |
| minimum.json | 11 | 0 | 0 |
| multipleOf.json | 11 | 0 | 0 |
| prefixItems.json | 11 | 0 | 0 |
| properties.json | 20 | 0 | 0 |
| ref.json | 2 | 0 | 0 |
| required.json | 18 | 0 | 0 |
| type.json | 80 | 0 | 0 |
| uniqueItems.json | 69 | 0 | 0 |
| vocabulary.json | 2 | 0 | 0 |

## 3. Representation burden (ADT_PRESSURE)

```text
parallel payload slots: 6  (kind, b, n, s, arr, obj)
JSON values instantiated across 434 fixtures: 2952
  by kind: {"obj": 858, "str": 926, "number": 480, "bool": 259, "null": 33, "arr": 396}
irrelevant-field initializations: 11361
invalid-state combos: 24 per-kind {"null": 5, "bool": 4, "number": 3, "str": 4, "arr": 4, "obj": 4}
```

## 4. Collection / query pressure (L2 structural)

| primitive | uses in validator |
| --- | --- |
| builtin_any | 3 |
| builtin_all | 5 |
| builtin_find | 0 |
| builtin_map_contains | 26 |
| builtin_keys | 6 |
| builtin_lookup | 28 |
| fold_index_loops | 5 |
| recursive validate (subschema) calls | 4 |
| manual any/all/find/contains | 0 |

Notes:
- properties / additionalProperties / required: keys + contains + all, direct.
- items / prefixItems: index `fold` loops for positional subschema application.
- contains: `any` + recursive `valid`.
- uniqueItems: **nested O(n^2) index `fold` pair loop** (manual pairwise; no pairwise/zip primitive) — main L2 collection pressure.

## 5. Numeric / string / library pressure

```text
numeric: same as L1 (no float mod; quotient-integer multipleOf;
         len i64 -> f64 casts for decimal bounds)
string:  len() = bytes -> split("") code-point workaround (str_len_cp)
library: no JSON parser (LIBRARY_GAP); no parse-float;
         no pairwise/zip primitive for uniqueItems
```

## 6. L2 candidates

```text
contains/any/all/find : ALREADY EXIST; contains uses any+valid directly -> NO-GO
uniqueItems            : O(n^2) manual nested fold required (json_eq pairwise);
                         no zip/pairwise primitive -> WATCH (01B replication)
recursive validate     : plain fn recursion works; Result<bool,string> needs a
                         `valid` unwrap wrapper inside predicates -> pressure noted
ADT_PRESSURE           : STRONG OBSERVED (11361 irrelevant inits)
payload enum           : CANDIDATE / HOLD FOR 01B REPLICATION
```

## 7. Friction log additions (L2)

```text
L2-P1 collection: uniqueItems = nested index fold pair loop (manual O(n^2))
L2-P2 ADT: subschema recursion requires valid() Result-unwrap wrapper
L2-P3 structural: positional application (items/prefixItems) needs index folds
L2-P4 manifest: schema-position key collection (property names not keywords)
L2-P5 harness: 500KB fixtures exceed default 100k AST-node guard;
               ALVA_MAX_AST_NODES=2000000 set (harness knob, not language)
```
