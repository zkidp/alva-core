# LANGUAGE-EVIDENCE-01A — JSV-L4a Report (frozen)

> Status: COMPLETE · zero agent / zero model token · baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry

## 1. Run matrix

| status | count |
| --- | --- |
| PASS | 716 |
| FAIL_SEMANTICS | 1 |
| BLOCKED_LANGUAGE | 0 |
| BLOCKED_COMPILER_BUG | 0 |
| HARNESS_ERROR | 0 |

### Per file (reference files + totals)

| file | PASS | FAIL_SEMANTICS | other |
| --- | --- | --- | --- |
| additionalProperties.json | 8 | 0 | 0 |
| allOf.json | 30 | 0 | 0 |
| anchor.json | 8 | 0 | 0 |
| anyOf.json | 18 | 0 | 0 |
| const.json | 54 | 0 | 0 |
| contains.json | 21 | 0 | 0 |
| default.json | 7 | 0 | 0 |
| enum.json | 51 | 0 | 0 |
| exclusiveMaximum.json | 4 | 0 | 0 |
| exclusiveMinimum.json | 4 | 0 | 0 |
| if-then-else.json | 30 | 0 | 0 |
| infinite-loop-detection.json | 2 | 0 | 0 |
| items.json | 29 | 0 | 0 |
| maxItems.json | 6 | 0 | 0 |
| maxLength.json | 7 | 0 | 0 |
| maxProperties.json | 10 | 0 | 0 |
| maximum.json | 8 | 0 | 0 |
| minItems.json | 6 | 0 | 0 |
| minLength.json | 7 | 0 | 0 |
| minProperties.json | 10 | 0 | 0 |
| minimum.json | 11 | 0 | 0 |
| multipleOf.json | 11 | 0 | 0 |
| not.json | 38 | 0 | 0 |
| oneOf.json | 27 | 0 | 0 |
| prefixItems.json | 11 | 0 | 0 |
| properties.json | 20 | 0 | 0 |
| ref.json | 76 | 0 | 0 |
| refRemote.json | 31 | 0 | 0 |
| required.json | 18 | 0 | 0 |
| type.json | 80 | 0 | 0 |
| uniqueItems.json | 69 | 0 | 0 |
| vocabulary.json | 4 | 1 | 0 |

## 2. Failures detail

`vocabulary__g00__t02`: custom metaschema (metaschema-no-validation.json) drives keyword activation — the metaschema declares validation keywords inactive. Implementing this requires metaschema-driven validation, which is outside L4a reference semantics (pre-registered L4a scope = static reference resolution). Classified FAIL_SEMANTICS (validator scope), NOT a language pressure. The other 2 tests of this group pass; the group tests vocabulary semantics, not references.

- `vocabulary__g00__t02` (vocabulary.json): FAIL_SEMANTICS — 

## 3. Representation burden (ADT normalized + domains)

```text
JSON values instantiated: 5896
irrelevant-field initializations: 22901
irrelevant per Json value: 3.884   (L1 3.808 / L2 3.847 / L3 3.855)
ADT_DOMAIN_COUNT: 1 (Json tagged record only)
  reference/context model: Ctx = plain 4-field record; resolution uses
  Result<T,string> + maps + string tags -> no second tagged-union domain
```

## 4. Reference-resolution burden

```text
ref helper definitions      13
ref helper call sites       16
registry lookup sites       5
JSON Pointer traversal      1 recursive fn (deref_step)
anchor lookup sites         1
URI/base helpers            4 (has_scheme, uri_dir, uri_authority, resolve_uri)
```

## 5. Context propagation width

```text
validate parameters:        3 (schema, data, ctx)
context fields carried:     4 (base, reg, res, anc)
valid() forwarding sites:   7
enter() sites (1-field change): 13
record-update Ctx sites:    7
full record Ctx construction: 1 (run_case ctx0)
```

## 6. Scope transitions

```text
$id base changes:      51
$anchor registrations: 8
anchor lookups:        1
resource boundary transitions: 3
```

## 7. Recursion / cycle handling

```text
max static ref chain depth: 3
self-ref group touches:     126
cross-resource refs:        56
recursive fns: validate (via valid), deref_step, collect
cycle guard: data-bounded recursion; no explicit cycle guard needed (infinite-loop-detection group passes via data descent)
```

## 8. URI/string workaround pressure

| manual operation | count |
| --- | --- |
| manual_split | 7 |
| manual_join | 4 |
| manual_slice | 2 |
| manual_prefix | 5 |
| manual_ends_with | 1 |
| percent_decode_url_decode | 1 |
| pointer_tilde_decode_joins | 1 |
| parse_int_for_index | 0 |

## 9. Candidates (L4a status)

```text
record update   : EXERCISED for context updates (7 record-update sites);
                  full reconstruction still needed once per case (ctx0)
payload enum    : STRONG CANDIDATE / HOLD (ADT_DOMAIN_COUNT=1 so far)
pairwise/zip    : WATCH
Result/predicate: WATCH (valid() sites: 7)
URI/string lib  : REAL WORKAROUND CLUSTER (see section 8) -> LIBRARY_GAP signal
```
