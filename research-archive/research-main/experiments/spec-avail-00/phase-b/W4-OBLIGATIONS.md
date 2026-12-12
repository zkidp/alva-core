# SPEC-AVAIL-00 — Phase B: W4 Obligations

```text
workload        : W4
candidate       : C05 — go-playground/validator#1575
title           : [Bug]: `validateFn` does not propagage errors upwards
whole-bundle    : 2314B8BBBE847438D65990B74FDA541569F6C1969A02E1DCEB742F97CD12478F
hash gate       : PASS (PHASE-B/HASH-VERIFICATION.md)
extraction lock : PHASE-B-EXTRACTION-LOCK.md (bfadf27)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W4-1 | When a struct field uses the `validateFn` tag and the struct implements `Validate() error`, the error returned by that method must be propagated into the validation result returned by `Struct(...)`. | issue body (reproduction; "the error returned from that function is never accesible in the result `e`") | comments c1/c2 (root-cause discussion); repo snapshot (base program) | SOURCE_CONSISTENT |
| W4-2 | The propagated error's underlying cause must be accessible to callers through the validation result/error API (casting to the validation error type must expose it), rather than only a generic `field validation failed on 'validateFn'` message. | issue body ("Only an error: ... is printed. Also casting to `validation.ValidationError` does not help.") | comments c1/c2; repo snapshot (base program) | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a-v2/bundles/C05/issue/issue.json` (title) | DUPLICATE_OF:W4-1 |
| body | `phase-a-v2/bundles/C05/issue/body.txt` | OBLIGATION:W4-1, OBLIGATION:W4-2 |
| comment c1 (peczenyj) | `phase-a-v2/bundles/C05/issue/comments.json` | SUPPORTING_ONLY (root-cause discussion and suggested designs; not authoritative requirements) |
| comment c2 (zemzale) | `phase-a-v2/bundles/C05/issue/comments.json` | SUPPORTING_ONLY (root-cause/translations discussion) |
| repo snapshot | `phase-a-v2/bundles/C05/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

W4-1 and W4-2 are independently violable (propagation without cause
accessibility, or cause accessibility without propagation) and are kept
separate. No cross-source duplicates. `earliest_availability_class`:
PRE_IMPLEMENTATION for both.
