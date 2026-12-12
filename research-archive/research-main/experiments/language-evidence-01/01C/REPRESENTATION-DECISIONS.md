# 01C — Representation decisions (audit log)

> Purpose: make the researcher-mediated "idiomatic implementation" choices
> explicit and auditable. This is the audit trail referenced by
> `LANGUAGE-EVIDENCE-01C-REPORT.md` §12; it is **not** an independent
> reviewer audit.

Common contract (frozen, all languages): same algorithmic obligations, same
34 acceptance cases, deep structural equality, `CASE <id> true|false`
harness output.

## Resolver

| language | result representation | decision rationale |
|---|---|---|
| Rust | `enum ResolveResult` (5 variants) | idiomatic Rust for closed variant domains; `match` is exhaustive |
| Go | struct `ResolveResult` with `Status` tag + parallel fields | Go has no sum types; tag + parallel fields is the common Go idiom (alternative: interface hierarchy was rejected as less direct for a closed 5-way result) |
| TS | discriminated union `type ResolveResult = … \| …` | idiomatic TS for closed variants under `strict`; narrowing gives exhaustiveness |
| Python | dict with `status` key | idiomatic small-program Python; dataclass union would add ceremony without runtime checking |
| Alva | `ResolveResult` record: status + 5 parallel fields | forced by the language; same shape as Go |

Traversal/state: all languages use sorted key iteration for determinism
(BTreeMap in Rust; `sort.Strings`/`sort.SliceStable` in Go; `Object.keys().sort()`
and Map in TS; `sorted()` in Python).

## Policy

| language | ordering mechanism | decision rationale |
|---|---|---|
| Rust | `sort_by` closure (priority desc, id asc) | native comparator closure |
| Go | `sort.SliceStable` | native stable sort |
| TS | `Array.prototype.sort` with comparator | stable since ES2019 |
| Python | `sorted` + key tuple `(-priority, id)` | native stable sort, tuple ordering |
| Alva | explicit `rule_lt` comparator + insertion sort | no custom-comparator sort in Alva |

## Event

| language | sort / group mechanism | decision rationale |
|---|---|---|
| Rust | `sort_by` stable; group via ordered vec + linear search | idiomatic; small inputs |
| Go | `sort.SliceStable`; group via ordered slice | idiomatic |
| TS | `Array.sort` stable; group via array + `findIndex` | idiomatic |
| Python | `sorted` + `cmp_to_key`; group via list + `next` | keeps exact contract for mixed-type keys while using stdlib sort |
| Alva | manual stable insertion sort; group via ordered vec scan | no custom-comparator sort; no `map<Json,…>` |

State threading: Alva is immutable with `record-update` (0 mutation sites);
all reference languages use idiomatic in-place mutation.

## Known sensitivity

The Go resolver result could alternatively be an interface-based hierarchy;
that would change M3's "invalid representable states" coding. The chosen
tag + parallel-fields shape is recorded here so a reviewer can see the
choice and re-code if desired.
