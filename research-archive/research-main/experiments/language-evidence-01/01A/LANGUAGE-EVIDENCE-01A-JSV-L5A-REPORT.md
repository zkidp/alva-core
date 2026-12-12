# LANGUAGE-EVIDENCE-01A — JSV-L5a Report (frozen)

> Status: COMPLETE · zero agent / zero model token · baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry

## 1. Run matrix

| status | count |
| --- | --- |
| PASS | 185 |
| FAIL_SEMANTICS | 0 |
| BLOCKED_LANGUAGE | 0 |
| BLOCKED_LIBRARY | 0 |
| BLOCKED_COMPILER_BUG | 0 |
| HARNESS_ERROR | 0 |

### Per file

| file | PASS | FAIL_SEMANTICS | other |
| --- | --- | --- | --- |
| dependentSchemas.json | 20 | 0 | 0 |
| unevaluatedItems.json | 67 | 0 | 0 |
| unevaluatedProperties.json | 98 | 0 | 0 |

## 3. Validation-return delta + annotation carrier

```text
validate return: Result<bool,string> -> Result<VRes,string>
VRes fields: 3 (ok, props: vec (prim string), items: vec (prim i64))
VRes helpers: vok, vprops, vitems, vmk, vpass, vfail, vand
new records: VRes
```

## 4. Merge / record-update / success-gating burden

```text
context record-updates:      13 (Ctx)
evaluation-state updates:    0 (VRes built via full vmk)
annotation merge sites:      33 (vand)
full record constructions:   40 (record VRes + call vmk)
success-gated append/union:  10 sites
manual union folds:          2 (union_str + union_i64)
```

## 5. Short-circuit delta

```text
contains early-exit disabled:  1 (all elements evaluated for indices)
anyOf early-exit disabled:     1 (all branches evaluated, successful merged)
oneOf double evaluation:       1 (count pass + union pass)
disabled early-exit sites:     3
```

## 6. Cross-ref propagation

```text
apply_ref / apply_dref return VRes: 1 / 1
annotations propagate through refs/dynamic refs: True
no extra context fields beyond L4b (6 fields)
```

## 7. Vocabulary growth

```text
helper fns: 81 (L4b ~45) · let: 122 · fold: 21
max if depth: L4b 7 -> L5a 8 (linear, not nonlinear)
```

## 8. Generics pressure (first concrete signal)

```text
generic algorithm shape: identical union(Vec<T>,Vec<T>) logic, T = string | i64
concrete A: union(Vec<string>) · B: union(Vec<i64>)
duplicated semantic nodes: 2 (identical fold bodies)
-> GENERIC_PRESSURE observed (2 duplicates); WATCH through 01B
```

## 9. ADT_DOMAIN_COUNT + normalized burden

```text
ADT_DOMAIN_COUNT: 1 (VRes is a plain record; evaluated state = vec string + vec i64; no tag+parallel-fields sum type; Result<T,string> unchanged)
irrelevant per Json value: 3.962 (L1 3.808 / L2 3.847 / L3 3.855 / L4a 3.884 / L4b 3.969)
```
