# LANGUAGE-EVIDENCE-01C — Cross-Language Reference Baseline (frozen)

> Status: **FROZEN（2026-08-20）** · protocol `01C-PROTOCOL.md` pre-registered
> before implementation · Alva compiler `alva-v0.14.1-rfc0008` (f54155f)
> unchanged · zero LLM agent trials.

## 1. Execution

Four languages × three frozen 01B workloads, same algorithmic contracts,
same 34 acceptance cases, deep structural equality, `CASE <id> true|false`
harness output identical to the Alva run logs.

| | Rust 1.97 | Go 1.27 | TS 5.9 (Node 24) | Python 3.14 |
|---|---:|---:|---:|---:|
| resolver | 11/11 | 11/11 | 11/11 | 11/11 |
| policy | 12/12 | 12/12 | 12/12 | 12/12 |
| event | 11/11 | 11/11 | 11/11 | 11/11 |
| **total** | **34/34** | **34/34** | **34/34** | **34/34** |
| determinism (3 replays) | identical | identical | identical | identical |

Per-run logs: `runs/<workload>-<lang>.run{1,2,3}.log`; hashes and
determinism flags: `01C-RESULTS.json`.

## 2. M1 correctness / determinism — all equal

Every language passes all 34 cases and is byte-identical across 3 runs.
Correctness and determinism are therefore held constant; the comparison is
about what the implementations had to express, not whether they work.

## 3. M2 semantic construct families (used, not available)

Raw mechanical counts in `01C-METRICS.json`; qualitative families below.

| family | Alva | Rust | Go | TS | Python |
|---|---|---|---|---|---|
| record/struct | ✓ | ✓ | ✓ | ✓ | (dict) |
| real sum type / union | ✗ | ✓ enum | ✗ | ✓ union | ✗ |
| generic abstraction written | 0 | 0 | 0 | 0 | n/a |
| map | ✓ | ✓ BTreeMap | ✓ | ✓ | ✓ dict |
| vec/list | ✓ | ✓ | ✓ | ✓ | ✓ |
| fold/loop | ✓ | ✓ | ✓ | ✓ | ✓ |
| pattern match | ✗ (if-chain) | ✓ match | switch | switch/narrowing | runtime |
| result/exception | ✓ result | ✓ Result | error | ✗ (throws) | exceptions |
| mutation | 0 (immutable) | ✓ (idiomatic) | ✓ | ✓ | ✓ |
| higher-order fn | ✗ | ✓ closures | ✓ | ✓ | ✓ |
| custom comparator | ✗ (hand-built) | ✓ sort_by | ✓ sort.SliceStable | ✓ Array.sort | ✓ sorted |

## 4. M3 variant representation burden (Resolver result) — centerpiece

Same domain: `Resolved(plan) | Conflict(pkg, cons) | Missing(pkg) |
Cycle(pkgs) | Error(msg)`.

| | representation | irrelevant slots | invalid representable states | manual tag checks | exhaustive |
|---|---|---|---|---|---|
| Alva | `ResolveResult` status + 5 parallel fields | yes, 4–5 per ctor | many (e.g. status=resolved + package set + message set) | if-chain, 5 branches | no |
| Rust | `enum ResolveResult` (5 variants) | 0 | 0 (type excludes) | 0 | yes (match) |
| Go | struct + Status tag + parallel fields | yes (same shape as Alva) | many (no type exclusion) | switch on Status | no |
| TS | discriminated union (5 members) | 0 | ~0 (literal status + per-member shape) | narrowing | yes in strict mode |
| Python | dict with `status` key | 0 at source level | unlimited (runtime only) | dict dispatch | no |

**Result:** Rust and TypeScript express this domain more cleanly than Alva.
Go's idiomatic shape is structurally identical to Alva's (tag + parallel
fields). This is consistent with — and externally contextualizes — the 01B
payload-enum NO-GO: the workloads never forced the resolver shape in more
than one domain, and even where it appears, mainstream languages with real
unions are cleaner. The cost of adding payload enums to Alva is therefore
not justified by current evidence.

## 5. M4 record-update / state-change burden

| | mechanism | sites | mutation | aliasing surface |
|---|---|---:|---|---|
| Alva | immutable record + `record-update` | 20 (5/6/9) | 0 | none (value semantics) |
| Rust | in-place mutation in pure fns | ~20 | yes | local only |
| Go | in-place mutation (maps/slices) | ~18–20 | yes | shared maps/slices |
| TS | in-place mutation of arrays/maps | ~3–7 | yes | shared references |
| Python | in-place mutation of dicts/lists | ~4–6 | yes | shared references |

Alva's state threading is the only one that is uniformly explicit,
immutable, and aliasing-free across all three workloads; every reference
language used idiomatic in-place mutation. The flip side: Alva pays
reconstruction sites (20) for that uniformity; reference languages pay less
boilerplate but inherit mutation/aliasing semantics.

## 6. M5 generic abstraction usage

Mechanically, `01C-METRICS.json` now separates two distinct notions:

```text
generic_type_applications       concrete uses (Vec<T>, Result<X>, ...)
                                Rust 11/5/21 · Go 0 · TS 0 · Py 0
generic_abstraction_definitions definitions (fn foo<T>, struct Foo<T>, ...)
                                Rust 0 · Go 0 · TS 0 · Py 0
```

Zero generic abstractions were written in any reference implementation
(Rust and TS have generics available). Concrete generic type applications in
Rust (`Vec<…>`, `Result<…>`, `BTreeMap<…>`) are usages of the standard
library, not abstractions authored for these workloads. The workloads did
not generate replicated algorithmic pressure across concrete types. This is
an external confirmation of the 01B generics NO-GO:

> Mainstream reference languages may expose generic abstraction facilities,
> but the studied workloads did not generate replicated algorithmic pressure
> requiring Alva to adopt them.

## 7. M6 library reliance

| capability | Alva | Rust | Go | TS | Python |
|---|---|---|---|---|---|
| JSON parse | n/a (loader) | **external serde_json** | stdlib encoding/json | stdlib JSON.parse | stdlib json |
| comparator sort | hand-built insertion sort | stdlib sort_by | stdlib sort.SliceStable | stdlib Array.sort | stdlib sorted |
| string ordering | workaround (sort-of-two) | native `<` | native `<` | native `<` | native `<` |
| regex / URI | missing (01A BLOCKED_LIBRARY) | stdlib/crates | stdlib | stdlib | stdlib |
| group-by | manual vec scan | manual | manual | manual | manual |

Only Rust needed an external dependency (serde_json — the standard choice).
The 01B workloads exercise no regex/URI, so those 01A library gaps do not
replicate here; comparator sort and string ordering do, and every reference
language has them natively where Alva does not.

## 8. M7 invalid-state / verification surface

| | statically excluded invalid states | runtime-only constraints |
|---|---|---|
| Alva | none for domain variants (tag+parallel) | status↔payload consistency manual |
| Rust | all variant mismatches | none |
| Go | none for tag+parallel | manual consistency |
| TS | most (discriminated union under strict) | a few narrowing edges |
| Python | none (dynamic) | everything manual |

## 9. Secondary metric — LOC (not a verdict)

| | resolver | policy | event | total |
|---|---:|---:|---:|---:|
| Alva template | 217 | 155 | 211 | 583 |
| Rust | 257 | 134 | 304 | 695 |
| Go | 313 | 209 | 362 | 884 |
| TS | 171 | 95 | 229 | 495 |
| Python | 112 | 57 | 129 | 298 |

Alva's LOC is mid-pack, not minimal. LOC is reported for transparency only;
the construct/variant/state/library/invalid-state metrics carry the
interpretation.

## 10. Coding rubric for structurally coded metrics

Protocol §5 splits metrics into mechanically extracted and structurally
coded. The structurally coded ones follow this short rubric:

| metric | rubric |
|---|---|
| M3 variant representation | inspect the resolver result type: count payload slots per constructor that are always-empty for that variant; enumerate representable but semantically invalid combinations (status↔payload mismatch); count manual tag-comparison sites; note whether the type system enforces exhaustiveness |
| M7 invalid-state surface | statically rejected = combinations the type system cannot express (Rust enum / TS discriminated union); runtime-only = combinations reachable but semantically wrong (Go/Alva tag+parallel; Python dict) |
| M4 aliasing model | mutation sites that share a reference into caller-visible state vs value-semantic reconstruction; explicit vs implicit update sites |
| M6 library classification | per capability: stdlib facility present / external dependency / hand-written replacement, by direct source inspection |

Coding was performed by the research process itself; a separate
representation-decision log (`REPRESENTATION-DECISIONS.md`) records the
idiomatic choices per language so the coding is auditable.

## 11. Threats to validity

- **Researcher-mediated "idiomatic" implementations.** Reference
  implementations were authored under a common frozen behavioral contract,
  but representation choices remain researcher-mediated; alternative
  idiomatic designs could shift structural metrics without changing
  correctness results (e.g. a Go interface-based variant hierarchy instead
  of tag + parallel fields).
- **Single experimental target language.** Alva is the only experimental
  language; cross-language results contextualize, not generalize.
- **Small cross-language set.** Three small workloads × four languages;
  results do not generalize to all software or all languages.
- **Same research process wrote all implementations.** No independent
  developer audit was performed; the representation-decision log is the
  audit trail, not an independent review.
- **No developer/user study, no performance study.** Claims are about
  semantic vocabulary, representation burden, and verification surface only.
- **Agent-coding effectiveness is out of scope.** Whether the smaller core
  improves LLM agent coding is the subject of the companion paper, not this
  baseline.

## 12. Synthesis — what Alva gains and gives up

**Alva gains (relative to these references, in these workloads):**

- uniform, explicit, immutable state updates (record-update) with no
  aliasing surface — Alva is the only language implementation that remains
  mutation-free across all three workloads;
- uniformly explicit deterministic ordering (sorted iteration, explicit
  comparators) — though reference languages were also made deterministic
  under the same discipline;
- a single compiler-owned representation for transport and domain data.

**Alva gives up:**

- real sum types: the resolver's variant result is strictly more burden than
  Rust/TS, equal to Go, and only better than Python's runtime checks;
- native comparator sort / string ordering: hand-built where references use
  stdlib;
- brevity: Python/TS are shorter; Alva is not the smallest.

**Consistency with 01A/01B decisions:**

- payload-enum NO-GO is externally consistent: the burden is real but
  single-domain, and other languages show a cleaner shape exists;
- generics NO-GO is externally consistent: no reference implementation wrote
  a generic abstraction for these workloads;
- record-update GO is externally consistent: it is the mechanism that lets
  Alva keep an immutable, mutation-free state model that the references only
  approximate with aliasing in-place updates;
- the 01A LIBRARY_GAP watch (comparator sort, string ordering, regex/URI) is
  externally confirmed as the real cross-language gap: every reference has
  these in stdlib.

The paper claim supported here is deliberately narrow and honest:

> Within a frozen 34-case cross-domain set, Alva's smaller core suffices
> with full correctness and determinism, at the cost of more explicit
> representation work in variant-shaped domains and the absence of some
> stdlib conveniences — a trade-off, not a superiority claim.

Combined with 01A, the paper-level claim becomes:

> **Across a standardized deep semantic workload, three independently frozen
> application workloads, and four mainstream reference languages, we find
> that increasing workload complexity does not imply proportional growth in
> Alva's language core. Evidence supports one load-bearing existing
> capability (record update), rejects two plausible additions under
> predeclared gates (payload sums and generics), and identifies library
> maturity—not core expressiveness—as the dominant remaining limitation.**
