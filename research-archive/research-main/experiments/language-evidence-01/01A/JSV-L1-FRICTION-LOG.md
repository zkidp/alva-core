# JSV-L1 — Friction Log (frozen)

> Status: COMPLETE · baseline alva-core `f54155f` (bin `alva-v0.14.1-rfc0008`).
> Every item = observed friction, tagged; no fixes applied during L1.
> Final run: **250 / 250 PASS** on official JSON-Schema-Test-Suite L1 subset.

## Observed friction

### L1-P1 — ADT_PRESSURE (OBSERVED, QUANTIFIED)

JSON value requires a recursive tagged union. Current language has unit-only
enums and records; the natural expression is a tag + parallel-fields record:

```text
(type Json (record
  (field kind (prim string))   ; manual discriminator
  (field b (prim bool))        ; irrelevant for most values
  (field n (prim f64))
  (field s (prim string))
  (field arr (vec Json))
  (field obj (map (prim string) Json))))
```

Quantified across 250 fixtures (1164 JSON values):

```text
parallel payload slots             6
irrelevant-field initializations   4432   (kind x unused slots)
invalid-state combos representable 24     (per kind: null 5, bool 4,
                                          number 3, str 4, arr 4, obj 4)
arbitrary kind string representable true  (kind is a free string)
```

Invalid states are representable (e.g. kind="number" but arr non-empty);
equality/iteration must be hand-rolled (see L1-P7).

### L1-P2 — LIBRARY_GAP / JSON grammar parsing (BLOCKED at baseline, bypassed by transport A)

No JSON parser exists in the language/stdlib. Attempting one exposes:

```text
- byte access via (get (to-bytes s) i) returns u8
- u8 cannot be compared with (int N): E_TYPE_001 (u8 vs i64)
- no char literals, no regex, no substring-by-index, no strip-suffix
- no parse-float (only parse-int)
```

Hand-rolled JSON grammar parsing is not feasible at baseline without FFI.
Approved transport A (schema-agnostic canonical transport) carries the generic
Json tree instead, so the L1 workload measures validator expressiveness, not
lexing. The parser gap remains a genuine LIBRARY_GAP for future workloads.

### L1-P3 — toolchain/environment (harness, not language)

`alva project build` requires `cargo` on PATH (`~/.cargo/bin`); non-login
shells do not have it. Harness must export PATH.

### L1-P4 — COMPILER_BUG candidates (NONE confirmed)

- Project-mode check behaves consistently with single-file check once source
  is balanced; module-name mismatch with `alva.toml` is tolerated (non-blocking).
- NUL / control characters in strings round-trip end-to-end at baseline
  (raw NUL in an Alva string literal compiles and runs; emoji likewise).
  No codegen escaping bug observed for the L1 string inventory.

### L1-P5 — STRING_SEMANTICS (workaround used, pressure recorded)

`(len s)` is byte length (Rust `len()`), but JSON Schema `minLength` /
`maxLength` count Unicode code points. Verified workaround:

```text
str_len_cp(s) = (len (split s "")) - 2
  "💩"   -> 3 - 2 = 1   (byte len would be 4)
  "💩💩" -> 4 - 2 = 2
  ""     -> 2 - 2 = 0
```

One representation helper required; emoji cases pass only via this hack.

### L1-P6 — NUMERIC_SEMANTICS (workarounds used, pressure recorded)

- `mod` is integer-only → no float modulo. `multipleOf` is implemented as a
  quotient-integer check: `q = a / b; q == (as f64 (as i64 q))`.
  L1 float edges pass: 0.0075/0.0001 = 75 (exact), 12391239123/1e-8 exact,
  1e308/0.123456789 = inf → cast saturates → false (expected).
- `num_is_int(n) = n == (as f64 (as i64 n))` (i64 saturation for |n| >= 2^63).
- `len()` is i64 → decimal bounds (minItems: 2.0) compared after casting to f64.
- Known residual (outside L1 set): integer multiples whose quotient exceeds
  i64 range would misclassify; no decimal/rational type exists.

### L1-P7 — ADT: record structural equality is lexeme-sensitive

Records derive `PartialEq`, but the transport stores numbers as
`(n=f64, s=lexeme)`, so `==` on whole Json records would treat `2` and `2.0`
as different. `const`/`enum` therefore need a manual `json_eq` (kind dispatch +
number-aware compare + index-based array equality + keys-based object
equality). One index `fold` loop is required for order-sensitive array
equality; object equality uses `keys` + `contains` + `all`.

## Running total

```text
ADT_PRESSURE           1 (L1-P1, quantified)
STRING_SEMANTICS       1 (L1-P5)
NUMERIC_SEMANTICS      1 (L1-P6)
ADT/equality           1 (L1-P7)
LIBRARY_GAP (JSON parse) 1 (L1-P2)
FFI_GAP                0 (transport A used, no FFI)
COMPILER_BUG           0
PERFORMANCE_GAP        0
```
