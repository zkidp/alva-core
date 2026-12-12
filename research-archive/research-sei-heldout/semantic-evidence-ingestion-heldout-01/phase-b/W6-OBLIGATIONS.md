# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B: W6 Obligations

```text
workload   : W6
candidate  : C06 — golangci/golangci-lint#6746
title      : staticcheck(SA4023): invalid memory address or nil pointer dereference
bundle     : phase-a/bundles/C06 (whole-bundle 693FE74D8C197CD9…)
hash gate  : PASS
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W6-1 | golangci-lint must not panic with a nil-pointer dereference when running the staticcheck SA4023 analysis on analyzed packages; the reported crash must be fixed so the linter completes without panicking. | title; body (stacktrace, "Panic: SA4023 … invalid memory address or nil pointer dereference", verbose output) | comments c2-c12 (reproducer attempts, root-cause hypothesis, workaround); repo snapshot | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a/bundles/C06/issue/issue.json` (title) | DUPLICATE_OF:W6-1 |
| body | `phase-a/bundles/C06/issue/body.txt` | OBLIGATION:W6-1 |
| comment c1 (boring-cyborg) | `phase-a/bundles/C06/issue/comments.json` | NON_NORMATIVE (auto greeting) |
| comments c2-c12 | `phase-a/bundles/C06/issue/comments.json` | SUPPORTING_ONLY (root-cause hypothesis, workaround, reproducer attempts; no authoritative override) |
| repo snapshot | `phase-a/bundles/C06/repo/tree.tar` | SUPPORTING_ONLY |

## Dedup record

Single obligation; no cross-source duplicates. Unresolved trigger conditions
(no public reproducer) are recorded as `unresolved_information` for C2, not
as obligation ambiguity: the required outcome (no panic) is explicit.
