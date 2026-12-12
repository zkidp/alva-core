# LANGUAGE-EVIDENCE-01A — JSV-L5b Report (frozen)

> Status: COMPLETE · zero agent / zero model token · baseline `f54155f`
> (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry.

## 1. Denominator (frozen)

```text
JSV-L5B-MANIFEST.json   54 tests / 11 groups
  patternProperties.json                6 groups
  L5a-excluded patternProperties
  interaction groups (unevaluatedProperties.json)  5 groups
inclusion rule          root + transitive resources within
                        L1..L5a U {patternProperties} U {$schema} U annotations
```

## 2. Primary result (pure baseline): BLOCKED_LIBRARY

`patternProperties` requires ECMA-262 dialect regex matching on property
names. The frozen baseline has no regex library and insufficient string
primitives to implement even the simple patterns in the suite
(`f.*o`, `a*`, `[0-9]{2,}`, `^.*bar$`, `^\p{Letter}+$`), let alone the
ECMA-262 dialect. Per pre-registered classification (Appendix D.2), all
54 primary cases are:

```text
BLOCKED_LIBRARY   54 / 54
```

This is the first BLOCKED_LIBRARY outcome in the ladder. It is a
**library-surface gap**, not a language-expressiveness gap — the Alva-side
state/annotation machinery from L5a is unaffected.

## 3. Secondary diagnostic — FFI rescue

A pinned Rust `regex` implementation was exposed through an `extern`
(`glue.regex_match`, `unsafe-ffi`, documented as a diagnostic only) and wired
into `kw_pattern_properties` (same VRes annotation logic as L5a). Result:

```text
FFI rescue: 54 / 54 PASS
```

The secondary PASS does **not** override the primary BLOCKED_LIBRARY; it
confirms the blocker is the regex library surface, not Alva's ability to
express pattern/state semantics. The patternProperties integration (including
unevaluatedProperties interaction) is fully expressible once a regex primitive
exists.

## 4. Classification

```text
BLOCKED_LIBRARY (primary, pure baseline)   54
FFI rescue PASS (secondary diagnostic)     54
```

## 5. Implications

```text
library gap:      regex/ECMA-262 matching absent (first hard library blocker)
language core:    patternProperties + unevaluated* interaction expressible
                  once regex exists (proven by FFI rescue)
candidates:       regex/string stdlib is now the strongest concrete gap;
                  no new language feature justified by L5b
```
