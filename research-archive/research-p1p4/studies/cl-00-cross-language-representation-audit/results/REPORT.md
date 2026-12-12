# CL-00 — Cross-Language Representation Audit

## Decision

`C_INCONCLUSIVE_REPRESENTATION_AUDIT`

The full ALVA representation is materially larger than the Python twin, but
the analysis-only W02-1 dependency slices are much closer. The frozen rule
required both byte and provider-token slice ratios to reach 1.5× in the same
direction; the observed slice ratios were 1.38× bytes and 1.60× tokens.
Therefore this audit does not collapse representation compactness, language
familiarity, and actionability into a causal language claim.

This result does not assert Python superiority, ALVA inferiority, or causal
proof of language familiarity.

## Representation inventory

| Representation | Files | LOC | UTF-8 source bytes | Top-level functions | Types/classes | Comment/docstring bytes |
|---|---:|---:|---:|---:|---:|---:|
| ALVA | 6 | 1,081 | 40,793 | 59 | 2 | 2,364 |
| Python dehinted | 7 | 220 | 7,486 | 13 | 1 | 219 |

The task-independent normalized full-source payloads were 41,036 bytes / 10,856
provider-counted tokens for ALVA and 7,775 bytes / 1,809 tokens for Python.
This is 5.45× by raw source bytes and 6.00× by the unified provider count.

Comments count exact comment-token/docstring-source bytes for Python and text
from each ALVA `;;` marker to line end; line-ending bytes are excluded.

## W02-1 reference dependency slice

| Slice | Files | Functions/types | LOC | Exact declaration bytes | Normalized payload bytes | Provider tokens |
|---|---:|---:|---:|---:|---:|---:|
| ALVA | 3 | 8 | 130 | 4,974 | 5,534 | 1,495 |
| Python | 3 | 5 | 87 | 3,611 | 4,015 | 934 |

The slice contains named declarations on the dependency loading, graph
ordering/validation, and error-propagation path. It was constructed without a
model and is analysis-only. Its bytes were not placed in any model input and
must not be reused as a future hint.

## Historical trajectory accounting

Python trajectories stop immediately before their first accepted edit; ALVA
trajectories run through termination. `Unique` means a source line coordinate
was delivered for the first time. `Duplicate` and `revisited` count later
delivery of the same coordinate, not coincidentally identical text elsewhere.

| Run | Successful reads | Unique source bytes | Duplicate bytes | Unique lines | Revisited lines | Relevant delivered bytes | Other source bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV-02 | 16 | 29,633 | 2,755 | 761 | 62 | 4,274 | 28,114 |
| DEV-03 | 14 | 30,453 | 0 | 750 | 0 | 4,974 | 25,479 |
| DEV-04 | 10 | 17,413 | 0 | 428 | 0 | 3,036 | 14,377 |
| PY-CAL-01 | 8 | 7,500 | 0 | 220 | 0 | 3,625 | 3,875 |
| PY-CAL-02 | 8 | 7,486 | 0 | 220 | 0 | 3,611 | 3,875 |

Task/requirements and other non-source read bytes were tracked separately and
were not folded into source burden: 16,728; 13,271; 13,271; 699; and 699 bytes,
respectively.

## Semantic-map accounting

| Payload | UTF-8 bytes | Unified provider input tokens |
|---|---:|---:|
| ALVA full normalized source | 41,036 | 10,856 |
| ALVA W02-1 slice | 5,534 | 1,495 |
| DEV-04 semantic map | 36,040 | 9,986 |
| Python full normalized source | 7,775 | 1,809 |
| Python W02-1 slice | 4,015 | 934 |

The DEV-04 map is an additional 9,986-token delivery under the unified count;
it is not a replacement credit against source/history. Cached input is not
deducted from any footprint. Its count differs slightly from DEV-04's original
paired incremental estimate because CL-00 uses one common source-only request
shape for all five payloads.

## Developmental actionability table

| Condition | First edit | Ordinal | Pre-edit actual tokens | Pre-edit source bytes | Final correctness | Total tokens |
|---|---|---:|---:|---:|---|---:|
| DEV-02 T | No | — | — | — | FAIL | 212,437 |
| DEV-03 T+PRIMER | No | — | — | — | FAIL | 213,051 |
| DEV-04 T+PRIMER+DELIVERED_MAP | No | — | — | — | FAIL | 222,524 |
| PY-CAL-01 RAW_SOURCE | Yes | 15 | 45,741 | 8,199 | PASS | 74,728 |
| PY-CAL-02 RAW_SOURCE_DEHINTED | Yes | 15 | 43,024 | 8,334 | PASS | 71,080 |

These are heterogeneous developmental trajectories, not replicated treatment
arms. No significance test was performed.

## Execution accounting

- Historical provider generations replayed: 0
- New model generation calls: 0
- Responses input-token counter calls: 5
- Measured successes / fallbacks: 5 / 0
- Pilot runs started: 0

The accompanying CL-PILOT-01 document is a six-run design draft only.
