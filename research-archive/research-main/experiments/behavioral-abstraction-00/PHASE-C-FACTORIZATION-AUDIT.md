# BEHAVIORAL-ABSTRACTION-00 — Phase C Factorization Audit

> Applies the frozen FACTORIZATION-AUDIT.md rubric to the frozen Phase-B
> implementations (commit d14ec52). No implementation was modified.
> GATES.md is NOT evaluated here (Phase D).

## C1. Source immutability check

```text
W1 05F46A455D638A329E76F5834D33EBCAB17EAF382C10FAC0D0E853DC6B5DF3AC  MATCH
W2 BBC319D2BB0A90868D4E531AC54766A36BC53CD79FF934A9CED2CA30BA3C62E1  MATCH
W3 91296617047FFAFFE8D3DAA10CB97EEB680DF63BF2721F200F2B41C4F181C61E  MATCH
W4 5EB2C9F37C8BF8D6E9C28A4EE00582C0796A3AE846B87FA9EA06026AA466E36A  MATCH
result: C1 PASS (all four match PHASE-B-FREEZE.md)
```

## C2-C7. Per-observation coding

### W1 — observation W1-O1: multi-key ordering of orders

```text
workload              : W1
source location(s)    : w1.alva — sort_key, key_index, sorted_orders,
                        used once at schedule_orders
observed workaround   : construct composite string key
                        (priority + due_date + id), natural-order string
                        sort of keys, then reorder orders by key lookup
behavior family       : comparator / order (key extraction)
operation skeleton    : produce a collection ordered by a domain-selected
                        key sequence
caller-selected variation : NONE within the workload — SPEC R2/R6 fix ONE
                        ordering rule (priority asc, due_date asc, id asc)
natural reuse sites   : 1 (sorted_orders called once)
existing mechanisms considered:
  ordinary named helper    : used — sort_key is a named helper; ordering is
                             nameable
  Any/All/Find             : not applicable to ordering
  Fold                     : used for key construction / rebuild
  natural-order sort       : used (composite keys)
  manual in-language factoring : possible (as implemented)
  extern-Rust FFI          : not used
best alternative under frozen language : the implemented composite-key
                        natural sort (or a fixed data-driven sort-by-key
                        helper)
why skeleton can/cannot be parameterized : the ordering rule is constant
                        within W1; there is no caller-controlled ordering
                        site, so no operation skeleton must vary
fixed-library-only resolution possible : YES — a fixed data-driven
                        sort-by-key operation (key path list) resolves W1
                        without changing the behavioral boundary
QUALIFIES / DOES_NOT_QUALIFY : DOES_NOT_QUALIFY
```

### W2 — observation W2-O1: (none qualifying)

```text
workload              : W2
source location(s)    : w2.alva — normalize_item, normalize_items and
                        helpers (unit/currency tables, parse, rounding)
observed workaround   : n/a
behavior family       : n/a
operation skeleton    : per-record parse + normalize + reject (fixed mapping)
caller-selected variation : NONE — SPEC R1-R11 fix one normalization table,
                        one rounding rule, one rejection order
natural reuse sites   : n/a (single per-record pipeline; no sorting)
existing mechanisms considered : ordinary named helpers (lower, trim_collapse,
                        parse_parts, unit/currency canonical, compute_error);
                        Any/All/Find not needed; Fold used; natural sort n/a;
                        manual factoring used; FFI not used
best alternative under frozen language : the implemented pipeline
why skeleton can/cannot be parameterized : n/a — no operation boundary must
                        vary by caller-selected behavior
fixed-library-only resolution possible : n/a
QUALIFIES / DOES_NOT_QUALIFY : DOES_NOT_QUALIFY (no candidate observation)
```

### W3 — observation W3-O1: output ordering of routes

```text
workload              : W3
source location(s)    : w3.alva — route_key, key_index, sorted_routes,
                        used once at route_all
observed workaround   : composite string key (priority + id) + natural-order
                        string sort + reorder
behavior family       : comparator / order (key extraction)
operation skeleton    : produce a collection ordered by a domain-selected key
caller-selected variation : NONE within the workload — SPEC R4 fixes ONE
                        ordering (priority asc, id asc)
natural reuse sites   : 1 (sorted_routes called once)
existing mechanisms considered : named helper (route_key) used; Fold used;
                        natural-order sort used; FFI not used
best alternative under frozen language : as implemented, or a fixed
                        data-driven sort-by-key
why skeleton can/cannot be parameterized : ordering rule is constant within
                        W3; no caller-controlled ordering site
fixed-library-only resolution possible : YES — fixed data-driven sort-by-key
QUALIFIES / DOES_NOT_QUALIFY : DOES_NOT_QUALIFY
```

### W3 — observation W3-O2: queue / priority derivation (noted, not qualifying)

```text
queue and priority are fixed categorical derivations (SPEC R2-R3). No
caller-selected behavioral variation; no operation skeleton must vary.
Recorded for completeness: DOES_NOT_QUALIFY.
```

### W4 — observation W4-O1: grouping and summary-key ordering

```text
workload              : W4
source location(s)    : w4.alva — key_of, unique_keys, sorted_summaries,
                        summarize
observed workaround   : composite key (service|level|message_id) +
                        natural-order string sort of summaries
behavior family       : comparator / order (key extraction)
operation skeleton    : group by a key and emit groups in key order
caller-selected variation : NONE within the workload — SPEC R1/R6 fix ONE key
                        and one output ordering
natural reuse sites   : 1 (summarize calls sorted_summaries once)
existing mechanisms considered : named helpers used; Any used (contains_str);
                        Fold used; natural-order sort used; FFI not used
fixed-library-only resolution possible : YES — fixed group-by-key and
                        data-driven sort resolve W4
QUALIFIES / DOES_NOT_QUALIFY : DOES_NOT_QUALIFY
```

### W4 — observation W4-O2: first/last boundary reduction (strongest candidate)

```text
workload              : W4
source location(s)    : w4.alva — first_ts_for and last_ts_for (two nearly
                        identical folds differing only by `<` vs `>`);
                        summary_for calls both
observed workaround   : duplicated fold skeleton with inline min (first) and
                        max (last) comparison
behavior family       : combination / reduction (min / max)
operation skeleton    : reduce over the valid events of a key group to a
                        boundary statistic
caller-selected variation : first = min, last = max (domain-supplied)
natural reuse sites   : 2 (first_ts_for, last_ts_for)
existing mechanisms considered:
  ordinary named helper    : the skeleton can be named, but the comparison
                             behavior (min vs max) cannot be passed as an
                             argument in frozen System L
  Any/All/Find             : not applicable to reductions
  Fold                     : used — the skeleton IS a fold; the reducer
                             cannot be parameterized
  natural-order sort       : not applicable
  manual in-language factoring : as implemented (two inline folds)
  extern-Rust FFI          : not used
best alternative under frozen language : the implemented duplicate folds, or
                        fixed min/max primitives applied to the key subset
why skeleton can/cannot be parameterized : the reduction behavior varies at
                        a stable boundary (first vs last), and frozen System L
                        has no mechanism to pass a comparison/reduction
                        behavior; the variation is not expressible as data
fixed-library-only resolution possible : YES — fixed general reductions
                        (min/max over a key-filtered subset), or fixed
                        first-ts/last-ts aggregation operations, resolve W4
                        without changing the behavioral-parameterization
                        boundary
QUALIFIES / DOES_NOT_QUALIFY : DOES_NOT_QUALIFY
                        (per frozen rubric rule 3: a fixed-library-only
                        resolution disqualifies; this is a fixed-reduction
                        convenience gap, not operation-skeleton behavioral
                        parameterization that fixed operations cannot absorb)
```

## C3. Cross-workload recurrence (documented, NOT auto-qualifying)

```text
W1 / W3 / W4 each implement multi-key record ordering via composite string
key + natural-order sort + reorder. This is a real, natural, cross-domain
recurrence in the frozen implementations. Per C3, it is not counted
automatically: under C6, a fixed data-driven sort-by-key operation resolves
each occurrence without changing System L's behavioral-parameterization
boundary, so each observation is a fixed-library convenience gap rather than
qualifying behavioral-parameterization pressure.
```

## Phase C result

```text
qualifying observations : 0
workloads with qualifying pressure : 0/4
```

Negative evidence is preserved as first-class output (W2 clean negative;
W1/W3/W4 ordering and W4 reduction coded DOES_NOT_QUALIFY under the fixed-
library challenge). No observation was weakened or inflated to reach a count.
