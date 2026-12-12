# LANGUAGE-EVIDENCE-01A — Final Clustering (frozen)

> Status: COMPLETE · L1..L5 all frozen · zero agent / zero model token ·
> baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · no compiler/language
> semantic modification.

## 1. L5 FINAL aggregate (L5a ∪ L5b, no double counting)

```text
JSV-L5a  185 tests / 70 groups    185 PASS    (unevaluated*, dependentSchemas)
JSV-L5b   54 tests / 11 groups     54 BLOCKED_LIBRARY (primary)
                                   54 PASS (FFI rescue, secondary)
```

## 2. Full ladder PASS matrix

| level | denominator | PASS | FAIL_SEMANTICS | BLOCKED_LIBRARY | other |
| --- | ---: | ---: | ---: | ---: | ---: |
| L1 primitives | 250 | 250 | 0 | 0 | 0 |
| L2 structural | 434 | 434 | 0 | 0 | 0 |
| L3 composition | 582 | 582 | 0 | 0 | 0 |
| L4a static refs | 717 | 716 | 1 (scope) | 0 | 0 |
| L4b dynamic refs | 42 (+2 optional) | 42 (+2) | 0 | 0 | 0 |
| L5a state core | 185 | 185 | 0 | 0 | 0 |
| L5b regex | 54 | 0 | 0 | 54 | 0 |

## 3. Friction clustering

### 3.1 Language-core expressiveness — strongly demonstrated

```text
primitive -> structural -> composition -> static graph/reference ->
dynamic scope -> annotation/state propagation
```

All expressible with the frozen baseline vocabulary:
`record + vec + map + Result<T,string> + immutable context`. No
BLOCKED_LANGUAGE anywhere; no compiler bug.

### 3.2 ADT pressure — strong locally, not generalized

```text
Json tagged-record burden:  ~3.8-4.0 irrelevant-field inits / Json value
                            (stable across all levels)
ADT_DOMAIN_COUNT:           1 throughout L4a/L4b/L5a
  reference mode / resolution path / dynamic scope / annotation state
  all absorbed by Result + record + vec + map (no second sum type)
payload enum verdict:       STRONG LOCAL PRESSURE in Json representation,
                            NOT YET GENERALIZED, HOLD FOR 01B
```

### 3.3 Record-update pressure — real but bounded

```text
L4a: 7 Ctx update sites -> L4b: 13 -> L5a: 13 (context) + 33 annotation merges
VRes evaluation state: 40 full constructions (vmk), 0 record-update
verdict: EXERCISED -> STRONG CANDIDATE (L4/L5); GO still requires 01B
```

### 3.4 Collection/query — broadly sufficient

```text
any/all/contains/keys/lookup direct; uniqueItems pair fold (L2), oneOf count
fold (L3), dyn_scan index scan (L4b) — single occurrences, WATCH only
```

### 3.5 Generics — first concrete signal (L5a)

```text
union_str / union_i64 identical fold bodies (Vec<string> vs Vec<i64>)
2 duplicated semantic nodes -> GENERIC_PRESSURE observed; WATCH through 01B
```

### 3.6 String/URI/regex library — the dominant real gap

```text
L1: JSON grammar parsing blocked (LIBRARY_GAP)
L4a: URI / JSON Pointer / percent / ~0~1 workaround cluster (7 split,
     4 join, 2 slice, 5 prefix, 1 decode)
L5b: regex/ECMA-262 matching BLOCKED (54/54 primary); FFI rescue 54/54
verdict: REPEATED REAL LIBRARY GAP across three independent functional
         domains (parsing / URI / regex) — strongest non-ADT improvement
         direction, still pending 01B evidence on the minimal reusable set
```

## 4. Candidate final status (01A)

```text
payload enum            STRONG LOCAL / NOT GENERALIZED / HOLD FOR 01B
record update           STRONG CANDIDATE (L4/L5 exercised) / 01B before GO
generics                WATCH (L5a first concrete duplicate) / 01B
pairwise / zip          WATCH (uniqueItems only)
collection/query        NO-GO (existing primitives sufficient)
Result/predicate comp   WATCH (no nonlinear growth)
string/URI/regex lib    REPEATED REAL LIBRARY GAP (strongest signal)
```

## 5. 01A conclusion

```text
STATE PROPAGATION        expressible cleanly: YES
  helper growth          81 fns (L4b ~45) — no evidence of
                         combinatorial/explosive growth; nonlinear growth
                         not observed (linearity not claimed from 2 points)
  partial-record updates 13 context + 33 annotation merges
  full reconstructions   40 (VRes)
  duplicated algorithms  2 (union_str/union_i64)
SHORT-CIRCUIT COST       disabled: contains, anyOf, oneOf-double — 3 sites
LIBRARY                  regex blocked 54 primary; FFI rescue 54/54
ADT                      domain count 1; Json burden 3.96-3.97/value
```

Alva's frozen baseline has carried the full semantic ladder from primitive
validation to annotation-dependent state propagation with one small
vocabulary; the remaining hard blockers are stdlib/string/regex ergonomics,
not core language expressiveness.

## 6. Handoff to 01B

01B (resolver / policy / event — AUTHORING_FROZEN) will test whether the
leading candidates (record update, generics, payload enum) replicate across
independent domains before any language feature is implemented.
