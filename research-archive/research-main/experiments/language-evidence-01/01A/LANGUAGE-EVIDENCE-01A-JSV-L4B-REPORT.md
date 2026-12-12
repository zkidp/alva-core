# LANGUAGE-EVIDENCE-01A — JSV-L4b Report (frozen)

> Status: COMPLETE · zero agent / zero model token · baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry

## 1. Run matrix

| status | count |
| --- | --- |
| PASS | 42 |
| FAIL_SEMANTICS | 0 |
| BLOCKED_LANGUAGE | 0 |
| BLOCKED_COMPILER_BUG | 0 |
| HARNESS_ERROR | 0 |

### Per file

| file | PASS | FAIL_SEMANTICS | other |
| --- | --- | --- | --- |
| dynamicRef.json | 42 | 0 | 0 |

## 2b. Secondary stress (optional/dynamicRef, pointer variant)

```text
tests: 2 (all PASS)
  CASE optional_dynamicRef__g00__t00 true
  CASE optional_dynamicRef__g00__t01 false
pointer-into-$id-resource scope handling verified (skips
intermediate resources)
```

## 3. Dynamic-scope representation

```text
scope type:  vec (prim string) (resource URIs, root-first)
dan type:    map (prim string) Json (resource#name -> schema)
fields added to Ctx: dyn, dan
push sites:  4
pop/unwind:  immutable record-update -> unwind is automatic (no explicit pop)
scope scan:  dyn_scan recursive index scan (outermost first)
```

## 4. Context-width delta

```text
Ctx fields:      4 -> 6
validate params: 3 (unchanged)
record-update Ctx sites: 7 (L4a 7 -> L4b 13)
enter() sites:   16
```

## 5. Dynamic resolution paths

```text
groups: 20; static classification:
  dynamic_eligible_plain_fragment          13
  no_dynamicRef                            5
  static_only_path                         2
STATIC_ONLY / DYNAMIC_SAME_TARGET / DYNAMIC_OVERRIDE: runtime
taxonomy; static eligibility above; all dynamic-eligible groups
pass (override + same-target + static-fallback paths).
```

## 6. Scope search burden

```text
dyn_scan definitions: 1 · call sites: 2
dan lookups: 2 · dan contains: 2
anchor-name concat sites: 5
(one recursive index scan; single occurrence -> WATCH)
```

## 7. URI/string incremental burden

```text
L4b-only helpers: is_plain_name, dyn_scan, apply_dref
incremental split (+1 over L4a), before (+0 over L4a), concat total 23
dynamic-ref logic adds scope machinery, not URI machinery (minimal delta)
```

## 8. ADT_DOMAIN_COUNT

```text
ADT_DOMAIN_COUNT: 1 (dyn = vec string, dan = map string Json -> no second tagged-union domain; L4b again does not independently replicate payload-enum pressure)
```

## 9. Representation burden (ADT normalized)

```text
JSON values instantiated: 912
irrelevant-field initializations: 3620
irrelevant per Json value: 3.969 (L1 3.808 / L2 3.847 / L3 3.855 / L4a 3.884)
```
