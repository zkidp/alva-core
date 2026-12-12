# CL-MECH-04 — Projection Uptake and Navigation Economy Audit

Decision: `B_STOP_STATIC_PROJECTION_AND_DESIGN_ON_DEMAND_NAVIGATION`.

CL-MECH-03 remains discovery (six runs / three pairs); CL-REP-01 remains independent replication (twelve runs / six pairs). They are not combined into a formal effect sample.

## Pairwise navigation

| Study | Rep | Task | Earlier | Δ edit ordinal | Δ pre-edit tokens | Δ unique source bytes | Δ other delivered bytes | Δ reads | Δ switches | Displacement |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| DISCOVERY | 0 | W02-1 | true | -4 | -23,798 | -9,819 | -9,373 | -4 | -1 | true |
| DISCOVERY | 0 | W02-2 | false | 0 | 14,855 | -8,647 | -8,833 | -3 | 0 | false |
| DISCOVERY | 0 | W02-3 | true | -4 | -17,224 | -8,529 | -8,529 | -2 | 0 | true |
| REPLICATION | 1 | W02-1 | false | None | null | 7,551 | 7,249 | 1 | -1 | false |
| REPLICATION | 1 | W02-2 | true | -3 | -19,530 | -8,425 | -8,365 | -2 | -1 | true |
| REPLICATION | 1 | W02-3 | true | None | null | 1,788 | 672 | 0 | 0 | false |
| REPLICATION | 2 | W02-1 | false | 0 | 31,841 | -559 | -161 | 0 | -1 | false |
| REPLICATION | 2 | W02-2 | true | -2 | -20,421 | -7,572 | -7,386 | -5 | -2 | true |
| REPLICATION | 2 | W02-3 | false | None | null | -37,078 | -25,298 | -13 | -4 | false |

## Mechanical interpretation

There are 5 paired-earlier-action pairs; 4/5 also meet the stricter navigation-displacement definition.
Earlier relevant-file/declaration access occurred in 2/5 positive pairs versus 1/4 negative pairs. Lower other-source consumption occurred in 4/5 versus 3/4; lower read breadth in 3/5 versus 3/4; and lower file switching in 3/5 versus 3/4.
Across the nine C1 runs, repeated static-outline delivery contributed 930,528 bytes and 265,680 provider-counted tokens through first edit or termination. In each of the four displacement-positive pairs with observed pre-edit deltas in both arms, the repeated outline-token footprint exceeded the observed pre-edit token saving.
Positive and negative pairs do not form a uniformly separated navigation signature, and the repeatedly delivered static projection has a substantial accounting footprint. The bounded next-node decision is therefore to stop extending the static projection and design on-demand navigation; this audit does not execute that node.

Projection/entity uptake is reported mechanically as subsequent read overlap and edit-file correspondence. No model intent is inferred. Reference slices were analysis-only and were never placed in model input.

Model generation calls: 0. Input-token counter calls: 0.
