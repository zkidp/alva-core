# BEHAVIORAL-ABSTRACTION-00 — Phase B Implementation Log

> What was written and why (ordinary implementation choices only).
> This log intentionally contains no QUALIFIES / DOES_NOT_QUALIFY / gate
> counts / expected GO-HOLD / behavioral-family counts / workaround claims.
> Those belong to Phase C/D.

## Environment

```text
compiler baseline : cd73ae8 (alva-core v0.14.1-preview.2 line)
compiler build    : cargo build --release on the experiment host
compiler binary   : /home/ubuntu/alva-cd73ae8/alva/target/release/alva
                    sha256 97309620b4faf0fbaecf53c9cc7dc3de60c9a71c9974a021d1052ed839688a53
acceptance runner : alva check <file> --json; alva build <file> --test
                    (generated Rust tests run under cargo test)
```

## Implementation approach

Each workload is a single Alva module with pure functions and one exported
entry function. Acceptance tests are generated deterministically from the
frozen `acceptance.json` files (tools/build_wN.py + tools/sexp.py) and assert
`actual == expected` for every frozen case.

Language mechanisms used, per workload:

- W1: named functions/calls, `let`/`if`/`fold` over `(range 0 n)`, `(get v i)`
  indexing, `(append ...)`, records + `record-update` (RFC-0001), natural-
  order `(sort ...)` over composite string keys (priority + due_date + id),
  `(concat ...)`, `(to-string ...)`, result `ok`/`err`.
- W2: same basics plus string manipulation via `(split ...)` / `(join ...)`,
  `(parse-int ...)` / `(is-ok ...)` / `(unwrap ...)` / `(err-value ...)`,
  `(as (prim f64) ...)` casts, integer arithmetic for decimal parsing and
  rounding (round-half-up via integer division), `(float ...)` literals.
- W3: same basics plus categorical string matching helpers and composite-key
  natural sorting of routes by (priority, id).
- W4: same basics plus `(any ...)` element-predicate for list membership,
  composite-key grouping, and composite-key natural sorting of summaries.

No extern-Rust FFI was used. No comparator, key-extractor, lambda, closure,
trait, or generic mechanism exists in the frozen baseline; implementations
use only the mechanisms listed above. Sorting of records by domain keys is
achieved with the frozen natural-order string sort over composite keys.

## Per-workload notes (ordinary engineering reasoning)

- W1: orders are sorted by composite key (single-digit priority + zero-padded
  date + id, which orders lexicographically as required), then placed
  greedily into the earliest day with remaining capacity; days are modeled as
  records with an accumulated load.
- W2: unit/currency matching is case-insensitive after trimming/collapsing
  whitespace (implemented with `split`/`join` and a per-character lowercase
  helper); decimals are parsed into integer/fraction parts to keep rounding
  exact; total is computed in integer cents with half-up rounding.
- W3: validation follows the frozen precedence order; queue and priority are
  derived from severity/type/tier; routes are emitted sorted by
  (priority, id) per the specification.
- W4: events are validated (integer timestamp, non-empty service/message_id,
  level in the five allowed values); valid events are grouped by composite
  key, with per-key totals, distinct payload counts, and first/last
  timestamps; summaries are emitted sorted by key.

## Correction fixes made during implementation (all ordinary correctness
   fixes, logged)

```text
- paren-balance / syntax issues in generated source (fixed in builders);
- `(range 0 n)` bounds must be expressions (fixed);
- test names must be lowercase snake_case (fixed);
- `type` is a reserved word, W3 field renamed to ticket_type (fixed);
- parse-int / is-ok / unwrap / err-value are expression tags, not callable
  functions (fixed).
```

No workload was edited after a later workload began to exploit a recurring
pattern; each implementation was written and validated independently from
its own frozen SPEC.md.
