# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B: W5 Obligations

```text
workload   : W5
candidate  : C05 — gammazero/deque#46
title      : avoid slice bound checks using unsafe
bundle     : phase-a/bundles/C05 (whole-bundle 7EE764D413C5AD8D…)
hash gate  : PASS
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W5-1 | After eliminating the redundant internal slice bounds check via unsafe access, the deque access functions (`Front`, `Back`, `At`, `Set`) must preserve their current bounds-checked observable behavior (correct access for in-bounds indices; existing boundary/error behavior preserved). | title; body ("Access functions ... check the bounds before accessing the slice. The internal slice bounds check is then unnecessary and could be eliminated using unsafe access") | repo snapshot (base program) | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a/bundles/C05/issue/issue.json` (title) | DUPLICATE_OF:W5-1 |
| body | `phase-a/bundles/C05/issue/body.txt` | OBLIGATION:W5-1 |
| comments | `phase-a/bundles/C05/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a/bundles/C05/repo/tree.tar` | SUPPORTING_ONLY |

## Dedup record

Single obligation; no cross-source duplicates. The obligation is a
refactor-preservation proposition: the issue requests the unsafe change and
relies on the manual bounds checks remaining sufficient for correctness.
