# SPEC-AVAIL-00 — Phase B: W6 Obligations

```text
workload        : W6
candidate       : C09 — go-task/task#2972
title           : Support masking credentials in remote include URLs
whole-bundle    : D7FDC8F1B9DD4047753AC56FB9012DC4D541131F7038AAE56D8644A4B01696A1
hash gate       : PASS (PHASE-B/HASH-VERIFICATION.md)
extraction lock : PHASE-B-EXTRACTION-LOCK.md (bfadf27)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W6-1 | Credential values embedded in remote include URLs (e.g., a token in a query parameter or in the userinfo/username position) must not be printed in full in any user-facing Task output that displays the URL (download error messages, the trust prompt, and `--verbose` output); the credential portion must be masked (e.g., `*****`). | issue body (Summary, "Task prints that URL in full every time it shows it"; `url.Redacted()` gap; expected masked output) | repo snapshot (base program) | SOURCE_CONSISTENT |
| W6-2 | The set of URL variables to mask must be selectable by the user via an explicit configuration naming those variables (e.g., a `remote.mask-vars` list in `.taskrc.yml` and/or a `TASK_REMOTE_MASK_VARS` environment variable), so that only the listed variables are masked and other URL variables remain readable. | issue body (proposed configuration and "Why not just mask every variable" rationale) | comment c1 (alternative headers-based design); repo snapshot (base program) | SOURCE_AMBIGUOUS |

W6-2 is SOURCE_AMBIGUOUS because the issue proposes a specific mechanism
("What could we try first", "What can we do?") without authoritatively
settling it, and the comment thread offers an alternative design; the
requirement that credentials be maskable is explicit, while the exact
configuration mechanism is not uniquely determined by the bundle.

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a-v2/bundles/C09/issue/issue.json` (title) | DUPLICATE_OF:W6-1 |
| body | `phase-a-v2/bundles/C09/issue/body.txt` | OBLIGATION:W6-1, OBLIGATION:W6-2 |
| comment c1 (trulede) | `phase-a-v2/bundles/C09/issue/comments.json` | SUPPORTING_ONLY (alternative headers-based design suggestion) |
| comment c2 (olifarhaan) | `phase-a-v2/bundles/C09/issue/comments.json` | NON_NORMATIVE (contribution-status question) |
| repo snapshot | `phase-a-v2/bundles/C09/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

W6-1 (mask credentials in URL output) and W6-2 (selectable mask-vars
configuration) are independently violable and kept separate. No cross-source
duplicates. `earliest_availability_class`: PRE_IMPLEMENTATION for both.
