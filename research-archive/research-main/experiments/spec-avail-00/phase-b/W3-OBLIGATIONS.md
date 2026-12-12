# SPEC-AVAIL-00 — Phase B: W3 Obligations

```text
workload        : W3
candidate       : C04 — BurntSushi/toml#451
title           : Re-definition of direct ancestor may pass undetected
whole-bundle    : 125E147DA6EF4619FE6718570CA3D090EF67FD0BD65AAAA756868A5746D395A7
hash gate       : PASS (PHASE-B/HASH-VERIFICATION.md)
extraction lock : PHASE-B-EXTRACTION-LOCK.md (bfadf27)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W3-1 | A TOML document that first establishes a key implicitly through a child (`a.b = "hello"`) and then redefines that key's direct ancestor concretely as a non-table value (`a = 7`) must be rejected by the decoder with an error (the redefinition must not pass undetected); this holds whether one or multiple child keys were defined first. | issue body (single-child reproduction and multi-child reproduction) | repo snapshot (base program; `parse.go` comment context cited in the issue) | SOURCE_CONSISTENT |
| W3-2 | Redefining a previously implicitly-defined table via a concrete table header must remain valid when no direct ancestor is redefined (e.g., `[a.b.c]` followed by `[a]`, as in `valid/implicit-and-explicit-after.toml`); the fix for W3-1 must not break this case. | issue body (explicit contrast with `valid/implicit-and-explicit-after.toml`) | repo snapshot (base program; the referenced toml-test file) | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a-v2/bundles/C04/issue/issue.json` (title) | DUPLICATE_OF:W3-1 |
| body | `phase-a-v2/bundles/C04/issue/body.txt` | OBLIGATION:W3-1, OBLIGATION:W3-2 |
| comments | `phase-a-v2/bundles/C04/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a-v2/bundles/C04/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

The single-child and multi-child reproductions express the same proposition
(direct-ancestor redefinition must error) and are recorded as one obligation
(W3-1) with two source records. W3-2 is distinct (valid redefinition must be
preserved) and independently violable. `earliest_availability_class`:
PRE_IMPLEMENTATION for both.
