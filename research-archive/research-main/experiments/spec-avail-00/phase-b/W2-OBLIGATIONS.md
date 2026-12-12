# SPEC-AVAIL-00 — Phase B: W2 Obligations

```text
workload        : W2
candidate       : C03 — go-yaml/yaml#1071
title           : leading spaces in multiline string: marshal/unmarshal fails
whole-bundle    : CE0FA523380248FC99659083367B9A4C33D089C40EB4C9204D48A7F5260CF37E
hash gate       : PASS (PHASE-B/HASH-VERIFICATION.md)
extraction lock : PHASE-B-EXTRACTION-LOCK.md (bfadf27)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W2-1 | A string value containing leading spaces and an embedded newline, when marshalled as a scalar inside a list item and then unmarshalled, must round-trip successfully (marshal output must be parseable by the library's own unmarshal, and the value must be reproduced); this must hold both for the default encoder and for an encoder with `SetIndent(1)`. | issue body (both reproduction snippets: default-encoder failing case and `SetIndent(1)` case) | repo snapshot (base program context) | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a-v2/bundles/C03/issue/issue.json` (title) | DUPLICATE_OF:W2-1 |
| body | `phase-a-v2/bundles/C03/issue/body.txt` | OBLIGATION:W2-1 (both test programs state the same proposition) |
| comments | `phase-a-v2/bundles/C03/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a-v2/bundles/C03/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

The two reproduction snippets in the body express the same semantic
proposition (leading-space multiline scalar round-trip) and are recorded as
one obligation with two source records. `earliest_availability_class` for
W2-1: PRE_IMPLEMENTATION.
