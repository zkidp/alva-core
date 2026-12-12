# LANGUAGE-EVIDENCE-01B — Cross-Domain Clustering + Final Candidate Decision

> Status: **FROZEN（2026-08-20）** · compiler `alva-v0.14.1-rfc0008`
> (f54155f) unchanged · zero LLM agents · zero model tokens.
>
> Preconditions per Appendix E.5: Resolver 11/11 → Policy 12/12 → Event 11/11
> → three workload evidence freezes → this unified clustering → final
> candidate decision.

## 1. Execution summary

| workload | acceptance | result | determinism (3 replays) | record-update sites |
|---|---:|---:|---|---:|
| R1 resolver | 11 cases | 11/11 PASS | byte-identical | 5 |
| R2 policy | 12 cases | 12/12 PASS | byte-identical | 6 |
| R3 event | 11 cases | 11/11 PASS | byte-identical | 9 |
| **total** | **34** | **34/34 PASS** | **identical SHA-256 ×3** | **20** |

Determinism replay manifest: `01B-DETERMINISM-REPLAY.json` (three runs per
workload, identical SHA-256).

All three implementations run on the frozen compiler without any language or
compiler change, without Rust FFI, and without loader-side semantic
preprocessing. The generic `Json` transport record (kind + b/n/s/arr/obj
parallel slots) is reused from 01A and is counted as **TRANSPORT_ADT** only.

## 2. Appendix E.1 — TRANSPORT_ADT vs DOMAIN_ADT

```text
TRANSPORT_ADT   generic Json tagged record      -> NOT counted as replication
DOMAIN_ADT      workload-owned sum-type workaround -> counted per workload
```

| workload | domain sum-type created? | classification |
|---|---|---|
| R1 resolver | `ResolveResult` = status string + 5 parallel payload slots (plan / package / constraints / packages / message), 5 constructors each filling empty defaults for the other slots, manual status discrimination in `result_to_json` | **DOMAIN_ADT #1 (strong)** |
| R2 policy | `PolicyResult` = plain aggregate (decision / matched / flags / default_applied); internal `Acc`, `SortSt` are plain aggregates | **negative control (none)** |
| R3 event | no workload-owned sum-type record; `stage`/`agg` variant-shaped data is dispatched via manual string if-chains directly on transport JSON (`Pipe`, `GroupAcc`, `SortSt` are plain aggregates) | **DOMAIN_DISPATCH only (no domain record)** |

The only workload that forced a tag + parallel-fields domain record is the
resolver. Policy (plain result record) and Event (dispatch on transport JSON,
no domain sum-type record) did not independently replicate the resolver's
shape.

## 3. Appendix E.2 — Record update re-validation: **GO (confirmed)**

Rule: 01A strong pressure + ≥ 2/3 workloads with the same shape (keep most
fields, change a few) + ≥ 3 natural update sites per workload + mechanical
estimate of reconstruction reduction.

| workload | natural record-update shapes | sites |
|---|---|---:|
| R1 resolver | WState threading: cmap append, order append, selected set, depmap set | 5 |
| R2 policy | Acc: has_deny / has_allow / flags / matched; SortSt: out / ins / pops | 6 |
| R3 event | GroupAcc: count / sum / min / max; SortSt: out / pops / ins; Pipe rec/payload | 9 |

All three workloads thread state by keeping most fields of a record unchanged
and updating a small subset; without `record-update` each site would become a
full-record reconstruction. 3/3 workloads, ≥ 3 sites each → **E.2 GO
candidate confirmed** (the capability already exists in the frozen compiler
as RFC-0007; this is load-bearing cross-domain re-validation, not a new
feature request).

## 4. Appendix E.3 — Payload enum: **NO-GO (1/3)**

Rule: ≥ 2/3 workloads producing independent DOMAIN_ADT → GENERALIZED
CANDIDATE; only in Json → NO-GO.

- R1 resolver: strong, quantified DOMAIN_ADT (`ResolveResult` 5 parallel
  slots, 4–5 irrelevant fields per constructor, manual status if-chain).
- R2 policy: none (negative control).
- R3 event: manual variant dispatch on transport JSON, but no domain
  sum-type record was forced → not an independent DOMAIN_ADT replication.

**1 strong + 1 dispatch-only / 3** → threshold not met → payload enum stays
**NO-GO** / watchlist. The resolver's `ResolveResult` is recorded as the
single strongest future data point if a later workload repeats the shape.

## 5. Appendix E.4 — Generics: **NO-GO (0/3)**

Rule: 01A `union_str`/`union_i64` + ≥ 2 workloads duplicating the same
algorithm solely because element/value type differs.

- R1: version/constraint logic is string-only; no cross-type duplication.
- R2: comparator/insertion sort is single-type (Rule); `str_lt` via
  `sort`-of-two is a string workaround, not generics pressure.
- R3: `key_gt`/`key_lt` branch on Json kind inside one function; sort is
  Json-keyed, not duplicated per concrete type.

0/3 workloads → generics **NO-GO** / watchlist.

## 6. L1-1 / L1-2 re-validation results

### L1-1 — Record update semantics

**RE-VALIDATED (3/3 workloads, 20 sites).** Every workload threads
accumulator/state records with partial updates. Confirms the 01A pressure is
cross-domain, not validator-specific.

### L1-2 — Minimal collection/query algebra

**PARTIALLY RE-VALIDATED.** `contains` (map via call form; vec via bare
form), `any`/`all`, and `sort` (lexicographic string vec) are present and
used. However:

- filter/map/group/sort pipelines are manual folds (Event: 6+ fold sites);
- no custom-comparator sort → manual insertion sort in Policy and Event
  (stable tie semantics required);
- no `map<Json, …>` → group-by requires an ordered vec scan with structural
  equality (Event), keeping first-appearance order manually.

Recorded as LIBRARY_GAP / collection-surface watch items, not as an
immediate language feature.

## 7. Friction taxonomy per workload

| friction | R1 resolver | R2 policy | R3 event |
|---|---|---|---|
| ADT_PRESSURE | ResolveResult tag + parallel slots, manual discrimination | — | stage/agg manual dispatch (transport) |
| LIBRARY_GAP | — | no string `<`; no custom-comparator sort | no custom-key sort; group-by scan |
| L1-1 record-update | 5 sites | 6 sites | 9 sites |
| L1-2 manual query/fold | walk/fold graph traversal | insertion sort | filter/map/group/sort folds |
| LANGUAGE_GAP | none required | none required | none required |
| COMPILER_BUG | none observed | none observed | none observed |
| FFI_GAP | none | none | none |

Compiler-behavior notes (documented, not failures): module name segments may
not start with a digit; `(call contains …)` is map-key containment while vec
containment is the bare `(contains …)` form; string ordering comparison is
not a primitive (workaround: `sort` on a two-element vec).

## 8. Final candidate decision

```text
record-update   GO (already implemented; cross-domain re-validated 3/3)
payload enum    NO-GO (1 strong / 3; resolver only; remains watchlist)
generics        NO-GO (0/3; remains watchlist)
```

No new language feature is justified by 01B alone. Next pressure to watch:
an independent workload repeating the resolver's variant-shaped result
(payload-enum watch), and a workload needing type-generic algorithms
(generics watch). Collection-surface library gaps (custom-comparator sort,
filter/map/group helpers, string ordering) are LIBRARY_GAP candidates for
capability-neutral hardening, not language grammar changes.
