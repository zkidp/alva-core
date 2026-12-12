# CL-MECH-03 — Compact Actionable Projection Study

Disposition: `COMPACT_PROJECTION_EARLIER_ACTION_AND_CLOSURE_SIGNAL`.

| Task | Condition | First edit | Pre-edit tokens | Unique source bytes | Relevant coverage | Requests left | Token headroom | First valid edit | Final check | Task | B/C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| W02-1 | C0 | 19 | 134,335 | 35,663 | 1.000 | 5 | 89,399 | n/a | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL |
| W02-1 | C1 | 15 | 110,537 | 25,844 | 0.910 | 9 | 114,180 | 2 | PASS | PASS | PASS/PASS |
| W02-2 | C1 | 19 | 147,560 | 29,784 | 1.000 | 5 | 74,429 | n/a | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL |
| W02-2 | C0 | 19 | 132,705 | 38,431 | 0.965 | 5 | 89,455 | n/a | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL |
| W02-3 | C0 | 21 | 161,511 | 40,520 | 1.000 | 3 | 59,032 | n/a | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL |
| W02-3 | C1 | 17 | 144,287 | 31,991 | 1.000 | 7 | 78,635 | 2 | PASS | FAIL | PASS/PASS |

C1 was paired-earlier on W02-1 and W02-3 under the frozen joint ordinal-and-provider-token rule. W02-2 had the same first-edit ordinal and higher pre-edit token consumption under C1.

W02-1 C1 reached compiler, task, and B/C PASS. W02-3 C1 reached compiler and B/C PASS but failed the behavioral task; compiler closure is not treated as behavioral correctness. W02-2 remained compile-failing in both conditions.

The exact outline costs 6,462 bytes and 1,845 provider-counted tokens per uncached delivery footprint. Cached input is retained in all provider totals.

Across the three C1 runs, the repeated outline footprint was 400,644 bytes / 114,390 provider-counted tokens (20, 22, and 20 generation requests respectively). This is an accounting footprint, not a deduction from cached or provider-reported usage.

All six runs used 130 generation requests, 136 measured input-token count calls with zero fallback, 130 model tool calls, and 1,309,722 provider-reported total tokens (1,285,513 input; 1,163,347 cached; 24,209 output). There were 13 accepted edits, two rejected edits, 13 automatic post-edit checks, and zero host/adapter defects.

This is ALVA-only developmental evidence. No significance test, Python comparison, language change, or replication was performed.
