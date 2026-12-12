# SPEC-AVAIL-00 — Phase B: W5 Obligations

```text
workload        : W5
candidate       : C06 — validatorjs/validator.js#2863
title           : `isRFC3339` accepts leap seconds at impossible instants
whole-bundle    : 505192B755295B0AC90A0EE82FF192DC3FC9F8BC781CC36E5AC4A29EE508C852
hash gate       : PASS (PHASE-B/HASH-VERIFICATION.md)
extraction lock : PHASE-B-EXTRACTION-LOCK.md (bfadf27)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W5-1 | `isRFC3339` must reject a seconds value of `60` at instants that cannot be a real leap second (i.e., `60` is acceptable only at `23:59:60` after the offset is applied), so inputs such as `2020-01-01T00:00:60Z` and `2009-05-31T14:53:60Z` must return false. | issue body (examples and RFC 3339 §5.6 reasoning) | repo snapshot (base program; existing valid list and #2841 referenced by the issue) | SOURCE_AMBIGUOUS |
| W5-2 | A genuine leap second instant (`2016-12-31T23:59:60Z`) must continue to be accepted (return true). | issue body ("A real leap second: correct") | repo snapshot (base program) | SOURCE_CONSISTENT |

W5-1 is SOURCE_AMBIGUOUS because the issue explicitly frames intended
strictness as an open question ("this is a question about intended
strictness rather than a straightforward bug, and it may well be
deliberate"; the existing valid list and #2841 currently keep the lenient
case). The proposition is preserved with all evidence and no preferred
interpretation is chosen. The issue's suggestion that leniency be documented
if intentional is NON_NORMATIVE for correctness purposes.

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a-v2/bundles/C06/issue/issue.json` (title) | DUPLICATE_OF:W5-1 |
| body | `phase-a-v2/bundles/C06/issue/body.txt` | OBLIGATION:W5-1, OBLIGATION:W5-2, NON_NORMATIVE (docs-suggestion segment) |
| comments | `phase-a-v2/bundles/C06/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a-v2/bundles/C06/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

W5-1 (reject impossible leap-second instants) and W5-2 (accept genuine leap
seconds) are independently violable and kept separate. No cross-source
duplicates. `earliest_availability_class`: PRE_IMPLEMENTATION for both.
