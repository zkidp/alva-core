# JSV-L4a — Friction Log (frozen)

> Status: COMPLETE · baseline alva-core `f54155f` (bin `alva-v0.14.1-rfc0008`).
> Final run: **716 / 717 PASS** (1 FAIL_SEMANTICS = custom-metaschema scope).

## L4a-P1 — CONTEXT PROPAGATION is the new structural cost

`validate(schema, data)` becomes `validate(schema, data, ctx)` where
`ctx = {base, reg, res, anc}` (4 fields). Context must be forwarded through
every recursive keyword (`valid()` sites: 7) and changed at resource
boundaries (`enter()` sites: 13; `record-update Ctx` sites: 7). One full
record construction (`(record Ctx ...)`) per case for `ctx0`.

**L1-1 re-validation**: `record-update` is exercised at 7 sites for context
field changes (base/res). Without it these would be full-record
reconstructions — the feature is doing real work here.

## L4a-P2 — REFERENCE-RESOLUTION BURDEN

13 helpers / 16 call sites:

```text
URI:        has_scheme · uri_dir · uri_authority · resolve_uri
Pointer:    pointer_decode · deref_step (recursive) · deref
Resources:  resource_of
Apply:      apply_uri · apply_frag · apply_pointer · apply_anchor · apply_ref
```

No second tagged-union domain appeared: resolution uses
`Result<Json,string>` + `map` + string tags. **ADT_DOMAIN_COUNT = 1**
(Json only) — the language's `Result` absorbs the predicted
ReferenceTarget/ResolutionResult sum-type pressure.

## L4a-P3 — URI/STRING WORKAROUND CLUSTER (LIBRARY_GAP signal)

```text
manual split           7   (URI fragments, path segments, scheme detection)
manual join            4   (dir rebuild, pointer ~1/~0 decode)
manual slice           2   (drop last path segment, authority)
manual prefix          5   (strip-prefix / before)
manual ends-with       1
percent decode         1   (url-decode; %25/%22 in pointers)
pointer ~0/~1 decode   1   (join∘split pairs)
```

Reference semantics are expressible; the string/URI surface is the friction.
Consistent with L1-P2 (JSON parser) — a repeated string/URI library
deficiency across workloads.

## L4a-P4 — RECURSION / CYCLE

Recursion is data-bounded: `validate`/`valid`, `deref_step`, `collect` recurse
only while descending data/schema; no explicit cycle guard needed
(infinite-loop-detection group passes). Max static ref chain depth 3;
126 self-ref group touches; 56 cross-resource refs.

## L4a-P5 — SCOPE TRANSITIONS

51 `$id` base changes, 8 `$anchor` registrations, 1 anchor lookup, 3 resource
boundary transitions (apply_uri/pointer/anchor each collect the target
resource). Base propagation through nested `$id` was the most error-prone
part (one bug: children walked with pre-`$id` base).

## L4a-P6 — ADT NORMALIZED (stable)

```text
L1 3.808 / L2 3.847 / L3 3.855 / L4a 3.884  irrelevant-field inits per Json value
```

## Classification of the 1 non-pass

`vocabulary__g00__t02` requires custom-metaschema-driven keyword activation
(metaschema-no-validation.json declares validation keywords inactive) — outside
pre-registered L4a reference scope. FAIL_SEMANTICS (validator scope), not
language pressure.

## Validator bugs fixed during authoring (not language evidence)

```text
- 2020-12 $ref coexists with sibling keywords (was: ref-only)
- root $id must enter context base before collect
- apply_pointer/apply_anchor must load + collect the target resource
- collect children must walk with the post-$id base (nearest-parent rule)
- reserved name 'ref' as param; (call err-value)/(call parse-int) -> tag forms
```

## Running total (L1..L4a)

```text
ADT_PRESSURE            stable ~3.8-3.9/value; ADT_DOMAIN_COUNT = 1
CONTEXT_PROPAGATION     NEW: 4-field Ctx threaded through 7 valid sites
REFERENCE_RESOLUTION    NEW: 13 helpers / 16 call sites
URI/STRING              NEW workaround cluster (LIBRARY_GAP signal)
COLLECTION_PRESSURE     carried (uniqueItems pair fold, oneOf count fold)
COMPILER_BUG            0
```
