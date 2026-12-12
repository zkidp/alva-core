# SPEC-AVAIL-00 — Phase B: W1 Obligations

```text
workload        : W1
candidate       : C01 — arran4/golang-ical#26
title           : [feature] jCal support (rfc 7265)
whole-bundle    : FCA4AC0CB5038066E1999D302410EE5F871AEA262A363D04127363D510E1429C
hash gate       : PASS (PHASE-B/HASH-VERIFICATION.md)
extraction lock : PHASE-B-EXTRACTION-LOCK.md (bfadf27)
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W1-1 | The library shall support jCal representation of calendar data as defined by RFC 7265 (the concrete representation semantics of RFC 7265 are referenced by the task but are not contained in the captured bundle). | title `[feature] jCal support (rfc 7265)` (issue/issue.json) | repo snapshot (base program context) | SOURCE_AMBIGUOUS |

Notes: the issue body is empty and there are no comments; the only
authoritative proposition in the bundle is the title's feature target.
Because RFC 7265's detailed semantics are external to the captured bundle,
the concrete checking-relevant content of W1-1 cannot be determined from
authoritative material alone and is reported as SOURCE_AMBIGUOUS (not
silently resolved).

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a-v2/bundles/C01/issue/issue.json` (title) | OBLIGATION:W1-1 |
| body | `phase-a-v2/bundles/C01/issue/body.txt` | NON_NORMATIVE (empty; no semantic content) |
| comments | `phase-a-v2/bundles/C01/issue/comments.json` | NON_NORMATIVE (no comments) |
| repo snapshot | `phase-a-v2/bundles/C01/repo/tree.tar` | SUPPORTING_ONLY (base program; not an obligation source) |

## Dedup record

No equivalent proposition appears in more than one source; no dedup was
needed. `earliest_availability_class` for W1-1: PRE_IMPLEMENTATION (title is
a pre-T0 captured artifact).
