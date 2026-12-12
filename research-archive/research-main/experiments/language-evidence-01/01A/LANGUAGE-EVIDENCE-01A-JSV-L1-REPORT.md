# LANGUAGE-EVIDENCE-01A — JSV-L1 Report (frozen)

> Status: COMPLETE · zero agent / zero model token · control-plane stack FROZEN · language semantics unchanged (baseline `f54155f`, bin `alva-v0.14.1-rfc0008`)

## 1. Run matrix

| status | count |
| --- | --- |
| PASS | 250 |
| FAIL_SEMANTICS | 0 |
| BLOCKED_LANGUAGE | 0 |
| BLOCKED_COMPILER_BUG | 0 |
| HARNESS_ERROR | 0 |

### Per file

| file | PASS | FAIL_SEMANTICS | other |
| --- | --- | --- | --- |
| boolean_schema.json | 18 | 0 | 0 |
| const.json | 37 | 0 | 0 |
| enum.json | 40 | 0 | 0 |
| exclusiveMaximum.json | 4 | 0 | 0 |
| exclusiveMinimum.json | 4 | 0 | 0 |
| maxItems.json | 6 | 0 | 0 |
| maxLength.json | 7 | 0 | 0 |
| maximum.json | 8 | 0 | 0 |
| minItems.json | 6 | 0 | 0 |
| minLength.json | 7 | 0 | 0 |
| minimum.json | 11 | 0 | 0 |
| multipleOf.json | 11 | 0 | 0 |
| required.json | 9 | 0 | 0 |
| type.json | 80 | 0 | 0 |
| vocabulary.json | 2 | 0 | 0 |

## 3. Representation burden (ADT_PRESSURE)

```text
Json representation: 1 tagged record type
parallel payload slots: 6  (kind, b, n, s, arr, obj)
JSON values instantiated across 250 fixtures: 1164
  by kind: {"bool": 71, "number": 244, "str": 440, "null": 20, "obj": 258, "arr": 131}
irrelevant-field initializations (kind x unused slots): 4432
invalid-state combos representable per kind: {"null": 5, "bool": 4, "number": 3, "str": 4, "arr": 4, "obj": 4}
invalid-state combos total: 24; arbitrary kind string: True
```

## 4. Collection / query pressure

| primitive | uses in validator |
| --- | --- |
| builtin_any | 2 |
| builtin_all | 2 |
| builtin_find | 0 |
| builtin_vec_contains | 0 |
| builtin_map_contains | 15 |
| builtin_keys | 2 |
| builtin_lookup | 15 |
| fold_index_loops | 1 |
| manual any/all/find/contains | 0 |

**L1-2 verdict:** any/all/find/contains already exist at baseline and are used directly (manual_any/all/find/contains = 0) → **NO-GO: capability already exists**. Array deep-equality still requires a manual index loop (`fold`) because record structural `==` is lexeme-sensitive for numbers.

## 5. Numeric / string / library pressure

```text
numeric:
  no float modulo (mod is integer-only) -> multipleOf via quotient + i64 cast round-trip
  num_is_int via (as f64 (as i64 n)) round-trip;  i64/f64 casts: 6/2
  len() is i64 -> decimal bounds compared by casting to f64
string:
  len() is byte length -> Unicode code-point length via split("") hack (1 helper: str_len_cp)
library:
  no JSON parser in language/stdlib (LIBRARY_GAP L1-P2) -> transport A carries generic Json
  no parse-float -> fixtures carry loader-interpreted f64 + exact lexeme (numeric interpretation is loader-side JSON semantics)
```

## 6. L1 candidates

```text
record update : NOT EXERCISED (fixtures build full records; no mutation workload) -> hold
contains/any/all/find : ALREADY EXIST, used directly -> NO-GO (no new work)
ADT_PRESSURE  : STRONG OBSERVED (4432 irrelevant inits, 24 invalid combos)
payload enum  : CANDIDATE / HOLD FOR 01B REPLICATION
GENERIC/json   : representation expressible; equality/iteration hand-rolled -> watch 01B
```

## 7. Friction log additions

```text
L1-P1 ADT_PRESSURE quantified (section 3)
L1-P2 LIBRARY_GAP: JSON grammar parsing not feasible at baseline (u8 vs i64 compare; no regex/substring); transport A bypasses
L1-P5 string-semantics: len() = bytes; codepoint counter via split("") workaround (verified on emoji + empty)
L1-P6 numeric-semantics: float mod absent; multipleOf = quotient-integer check; large-i64 multiples > 2^63 misclassify (not in L1 set)
L1-P7 ADT: record structural equality is lexeme-sensitive -> manual json_eq needed for const/enum
COMPILER_BUG: none observed (NUL/control chars in strings round-trip end-to-end at baseline)
```
