# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B: W1 Obligations

```text
workload   : W1
candidate  : C01 — tidwall/gjson#394
title      : Result.Uint and Result.Int silently overflow on large numbers
bundle     : phase-a/bundles/C01 (whole-bundle 58D2F87EAAF25A33…)
hash gate  : PASS (verified against CAPTURE-MANIFEST before unseal)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W1-1 | `Result.Uint()` must not silently overflow: when a JSON number exceeds the `uint64` maximum (e.g., `18446744073709551616`), the parse must fail (`ok = false`) rather than return a wrapped value, so the library falls back to its float conversion and does not return a corrupted value. | title; body (Description, Root Cause, Reproduction, Proposed Fix) | repo snapshot (base program) | SOURCE_CONSISTENT |
| W1-2 | `Result.Int()` must not silently overflow: when a JSON number exceeds the `int64` representable range, the parse must fail (`ok = false`) rather than return a wrapped value, so the library falls back to its float conversion and does not return a corrupted value. | title; body (Description, Reproduction output for `Int()`) | repo snapshot (base program) | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a/bundles/C01/issue/issue.json` (title) | DUPLICATE_OF:W1-1, DUPLICATE_OF:W1-2 |
| body | `phase-a/bundles/C01/issue/body.txt` | OBLIGATION:W1-1, OBLIGATION:W1-2 |
| comments | `phase-a/bundles/C01/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a/bundles/C01/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

W1-1 and W1-2 are independently violable (`parseUint`/`Uint()` vs
`parseInt`/`Int()` are separate paths) and are kept separate. No cross-source
duplicates.
