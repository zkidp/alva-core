# STDLIB-MATURATION-00 — Roadmap

```text
status: ENGINEERING_MILESTONE_IMPLEMENTED_PENDING_ARCHITECTURE_REVIEW
```

## Ordering

```text
1. JSON milestone committed/pushed (feat/stdlib-json-v1)          DONE
2. Resolve JSON-TYPE-ARCHITECTURE-QUESTION                        PENDING (gates main)
3. alva.std.string  — no new language features                    DONE
4. REUSABLE-BEHAVIOR-01 — protocol/design only, no implementation NEXT (parallel)
5. regex / URI / fs / time stdlib slices                          AFTER string
6. collections HOFs (sort_by/map/filter/group_by)                 AFTER callable decision
```

## alva.std.string v1 scope (no language core change)

```text
inspection:    is_empty, starts_with, ends_with, contains
normalization: trim, trim_start, trim_end, lower, upper
transformation: replace, substring, repeat
decomposition: lines, chars (code points)
composition:   (join/split remain language builtins)
conversion:    from_utf8 (bytes_utf8 = existing to-bytes)
```

Unicode discipline for string v1:

```text
len (builtin)   = byte length (existing semantics, unchanged)
chars           = Unicode code points (scalars), explicitly named
substring       = byte offsets, errors on non-char-boundary / out-of-range
grapheme segmentation = deferred to a future alva.std.unicode module
```

String v1 must not accidentally promise a complete Unicode text model.

## REUSABLE-BEHAVIOR-01 (protocol-only)

Design packet lives in `reusable-behavior-01/`. Candidate progression, each
level gated by replicated pressure:

```text
Level 0  dedicated binders (any/all/find/fold)          — current
Level 1  named function reference
Level 2  typed callable parameter (Fn<A,B>)
Level 3  non-capturing lambda
Level 4  capturing immutable closure
Level 5  mutable/stateful closure
```

Evidence may authorize any prefix of this ladder; it does not authorize the
whole ladder. `BEHAVIORAL-ABSTRACTION-00` (0/4) is the governing prior.
