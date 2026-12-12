# JSV-L4b — Friction Log (frozen)

> Status: COMPLETE · baseline alva-core `f54155f` (bin `alva-v0.14.1-rfc0008`).
> Final run: **42/42 PASS (core) + 2/2 PASS (optional secondary stress)**.

## L4b-P1 — DYNAMIC SCOPE via vec + immutable context (positive evidence)

Dynamic scope is naturally expressed as:

```text
Ctx.dyns : vec (prim string)   resource URIs, root-first
Ctx.dan  : map (prim string) Json   resource#anchor-name -> schema
```

Push = `record-update` (4 push sites); pop/unwind = immutable context
(automatic, no explicit pop). Max observed scope depth is data-bounded;
`dyn_scan` is one recursive index scan (outermost-first), matching the spec's
outermost-to-innermost search and the "bookending" requirement.

## L4b-P2 — CONTEXT-WIDTH DELTA

```text
Ctx fields:       4 -> 6   (+dyns, +dan)
validate params:  3 (unchanged)
record-update Ctx sites: 7 -> 13
enter() sites:    16
```

The dynamic-scope machinery roughly doubles record-update context sites
(7 -> 13) but adds NO new record type and NO second tagged-union domain.

## L4b-P3 — DYNAMIC RESOLUTION PATHS

Static eligibility: 13 groups use plain-name `$dynamicRef` fragments
(dynamic-eligible), 5 groups have no `$dynamicRef`, 2 are static-only paths.
Runtime: all dynamic-eligible groups pass, including DYNAMIC_OVERRIDE
(outermost-scope anchor wins: typical-dynamic, multiple-paths, leaving-scope,
avoids-root), DYNAMIC_SAME_TARGET, and STATIC fallback (non-bookended /
non-plain fragments behave like `$ref`).

## L4b-P4 — SCOPE SEARCH BURDEN

```text
dyn_scan definitions: 1 · call sites: 2 (incl. recursion)
dan lookups: 2 · dan contains: 2 · anchor-name concat: 5
```

One recursive index scan; single occurrence -> WATCH, not a new primitive.

## L4b-P5 — ADT_DOMAIN_COUNT = 1 (important negative)

```text
dyn = vec string · dan = map string Json · ReferenceMode/Resolution
not materialized as tag+parallel-fields records
-> L4b again does not independently replicate payload-enum pressure
```

The predicted `ReferenceMode = Static|Dynamic` / `Resolution =
Direct|Override|Missing` sum types were absorbed by existing
`Result<T,string>` + map + string tags. Payload-enum evidence keeps narrowing.

## L4b-P6 — URI/STRING INCREMENTAL BURDEN (minimal)

L4b adds 3 helpers (is_plain_name / dyn_scan / apply_dref) and only +1 split
over L4a. `$dynamicRef` costs scope logic, not more URI machinery — URI/string
friction stays at the L4a level.

## L4b-P7 — ADT NORMALIZED (slight uptick)

```text
3.969 / value (L1 3.808 / L2 3.847 / L3 3.855 / L4a 3.884)
```

The dynamicRef fixtures carry heavier inline `$id`/`$defs` nesting; per-value
cost remains ~4.

## Validator bugs fixed during authoring (not language evidence)

```text
- dynamic scope push must enter the target's $id resource, not the pointer's
  intermediate resource ("skips intermediate resources")
- $dynamicAnchor must also register in the static anchor map ($ref to it)
- field name 'dyn' collides with Rust keyword -> dyns
```

## Running total (L1..L4b)

```text
ADT_PRESSURE            ~3.8-4.0/value; ADT_DOMAIN_COUNT = 1 throughout L4a/L4b
CONTEXT_PROPAGATION     Ctx 6 fields; 13 record-update sites
DYNAMIC SCOPE           vec + immutable ctx; 1 recursive scan; no new primitives
URI/STRING              workaround cluster stable (L4a level; +1 split in L4b)
COLLECTION_PRESSURE     carried (pair fold / count fold / dyn_scan)
COMPILER_BUG            0
```
