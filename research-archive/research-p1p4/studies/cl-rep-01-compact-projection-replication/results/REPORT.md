# CL-REP-01 — Exact Replication of Compact Projection Signal

Primary disposition: `COMPACT_PROJECTION_PARTIALLY_REPLICATED`.

| Rep | Task | C0 edit/tokens | C1 edit/tokens | Paired earlier |
|---:|---|---:|---:|---|
| 1 | W02-1 | 16 / 78,825 | none | false |
| 1 | W02-2 | 23 / 182,955 | 20 / 163,425 | true |
| 1 | W02-3 | none | 16 / 126,490 | true |
| 2 | W02-1 | 19 / 137,036 | 19 / 168,877 | false |
| 2 | W02-2 | 21 / 170,808 | 19 / 150,387 | true |
| 2 | W02-3 | 24 / 213,519 | none | false |

Exploratory paired-earlier proportion: 3/6. W02-1: 0/2; W02-2: 2/2; W02-3: 1/2.

Construction closure was mixed. Four runs reached a check-valid revision after an accepted edit: two C0 runs and two C1 runs. Only `CLR01-R1-W02-1-C0` finished with task correctness and all B/C regressions passing. The remaining final dispositions were either task failure on a check-valid baseline or compile failure; this replication therefore does not establish a closure gain.

Across all 12 runs, execution used 238 generation requests and 2,293,855 actual provider tokens (2,254,966 input, including 2,050,360 cached input, and 38,889 output). There were 238 model tool calls, 22 edit attempts, 21 accepted edits, one rejected edit, and 21 automatic post-edit checks. No host-adapter defect, retry, replacement, or extra run occurred.

The exact 6,462-byte / 1,845-token outline was repeated on every C1 request as frozen. Across 104 C1 generation requests, its cumulative footprint was 672,048 UTF-8 bytes and 191,880 provider-counted tokens; cached input was not deducted.

The discovery runs are excluded. This small independent replication provides no superiority or significance claim.
