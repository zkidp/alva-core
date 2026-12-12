# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B: W3 Obligations

```text
workload   : W3
candidate  : C03 — go-ozzo/ozzo-validation#174
title      : bug about type alias
bundle     : phase-a/bundles/C03 (whole-bundle 95CD5625974F1011…)
hash gate  : PASS
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W3-1 | Validation of a struct field whose type is an alias of a slice and implements `driver.Valuer` must validate the field's actual value (e.g., `Length(1,3)` on a two-element slice must pass); adding or removing a pointer on the `Value()` receiver must not unexpectedly flip the validation outcome. | title; body (reproduction, "!!!!" notes, final paragraph) | comment c1/c2 (workaround suggestions); comment c3 (behavioral explanation); repo snapshot | SOURCE_CONSISTENT |

Note: comment c3 (supporting) explains the behavior as intentional
`driver.Valuer` unwrapping; per the frozen source policy, supporting
evidence does not override the authoritative bug report.

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a/bundles/C03/issue/issue.json` (title) | DUPLICATE_OF:W3-1 |
| body | `phase-a/bundles/C03/issue/body.txt` | OBLIGATION:W3-1 |
| comment c1 (bokunodev) | `phase-a/bundles/C03/issue/comments.json` | SUPPORTING_ONLY |
| comment c2 (bokunodev) | `phase-a/bundles/C03/issue/comments.json` | SUPPORTING_ONLY |
| comment c3 (nguyenvantuan2391996) | `phase-a/bundles/C03/issue/comments.json` | SUPPORTING_ONLY (disputes bug classification; does not override authoritative body) |
| repo snapshot | `phase-a/bundles/C03/repo/tree.tar` | SUPPORTING_ONLY |

## Dedup record

Single obligation; no cross-source duplicates.
