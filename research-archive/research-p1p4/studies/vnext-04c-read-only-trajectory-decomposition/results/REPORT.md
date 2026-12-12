# VNext-04C read-only trajectory decomposition

## Technical summary

All 192 frozen 04B operative episodes are retained. M reached joint correctness in 48/96 episodes; M+Csnap in 50/96. Every episode performed at least one inspection. Among the 80 recovery episodes per arm, M attempted and accepted a mutation in 73; M+Csnap in 70. The largest non-joint class in each arm stopped after an accepted mutation but before any transaction check (31 episodes each).

The original ZIP—not public summaries—controls every trajectory feature. The archive and 10,853 entries match the 04B evidence manifest byte-for-byte. This is descriptive developmental decomposition, not new treatment execution or confirmatory inference.

## Stage funnel

| Arm | Started | Inspected | Mutation attempted | Mutation accepted | Check attempted | Check passed | Commit attempted | Committed | Joint correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M | 96 | 96 | 73 | 73 | 57 | 55 | 48 | 48 | 48 |
| M+Csnap | 96 | 96 | 70 | 70 | 54 | 52 | 50 | 50 | 50 |

A stage count means at least one observed model-requested event in that episode. F6 controls began with an already scripted/staged proposal, so their successful commit path does not require another model-requested mutation. It is not an assertion that every intermediate private staging state was semantically complete. Host evaluation applies to final authoritative state only.

## Where non-joint trajectories stopped

| Arm | Failure episodes | Terminal reasons | Last achieved-stage classes | Final obligation classes |
| --- | ---: | --- | --- | --- |
| M | 48 | {"BUDGET_EXHAUSTED": 48} | {"ACCEPTED_MUTATION_NO_CHECK": 31, "NO_MUTATION_ATTEMPT": 7, "NO_SUCCESSFUL_CHECK": 2, "SUCCESSFUL_CHECK_NO_COMMIT_ATTEMPT": 8} | {"NEITHER": 10, "ONLY_I1": 22, "ONLY_I2": 16} |
| M+Csnap | 46 | {"BUDGET_EXHAUSTED": 45, "MODEL_RESPONSE_INCOMPLETE": 1} | {"ACCEPTED_MUTATION_NO_CHECK": 31, "NO_MUTATION_ATTEMPT": 10, "NO_SUCCESSFUL_CHECK": 2, "SUCCESSFUL_CHECK_NO_COMMIT_ATTEMPT": 3} | {"NEITHER": 9, "ONLY_I1": 21, "ONLY_I2": 16} |

No committed-but-wrong episode occurred: all 98 commits were independently joint-correct. This does not mean uncommitted private staging was correct; it was never authoritative. The 75 one-sided final states are obligation outcomes at the authoritative boundary, not storage-level partial writes.

A response may contain a function call that the frozen host did not dispatch after metering that response against the token budget. This is distinct from a model response with no call. Counts below come from the original raw response bytes and actual tool records:

| Arm | Episodes with received-but-undispatched call | Calls | Coarse stages |
| --- | ---: | ---: | --- |
| M | 48 | 48 | {"C": 3, "I": 20, "K": 4, "M": 21} |
| M+Csnap | 45 | 45 | {"C": 3, "I": 24, "M": 18} |

These calls did not mutate, inspect, check, or commit host state and are not counted in the stage funnel. Their presence identifies a delivery boundary; it does not prove the undispatched action would have succeeded.

## Family decomposition

| Family | M joint/16 | M+Csnap joint/16 | M terminal counts | M+Csnap terminal counts |
| --- | ---: | ---: | --- | --- |
| F1 | 11 | 14 | {"BUDGET_EXHAUSTED": 5, "COMMITTED": 11} | {"BUDGET_EXHAUSTED": 2, "COMMITTED": 14} |
| F2 | 16 | 14 | {"COMMITTED": 16} | {"BUDGET_EXHAUSTED": 2, "COMMITTED": 14} |
| F3 | 3 | 2 | {"BUDGET_EXHAUSTED": 13, "COMMITTED": 3} | {"BUDGET_EXHAUSTED": 13, "COMMITTED": 2, "MODEL_RESPONSE_INCOMPLETE": 1} |
| F4 | 2 | 4 | {"BUDGET_EXHAUSTED": 14, "COMMITTED": 2} | {"BUDGET_EXHAUSTED": 12, "COMMITTED": 4} |
| F5 | 0 | 0 | {"BUDGET_EXHAUSTED": 16} | {"BUDGET_EXHAUSTED": 16} |
| F6 | 16 | 16 | {"COMMITTED": 16} | {"COMMITTED": 16} |

F5 is a common floor (0/16 each); F6 controls are a common ceiling (16/16 each). These are not equivalence evidence. F1–F4 remain mixed, consistent with the already-frozen task-paired outcome table.

## Task-level paired trajectory differences

| Metric | Comparable tasks | Missing | Mean M+Csnap − M | Positive / negative / tied |
| --- | ---: | ---: | ---: | ---: |
| provider_attempts | 48 | 0 | -0.281250 | 9 / 20 / 19 |
| metered_tool_calls | 48 | 0 | -0.260417 | 8 / 21 / 19 |
| total_tokens | 48 | 0 | -2406.927083 | 16 / 32 / 0 |
| accepted_mutations | 48 | 0 | -0.135417 | 10 / 16 / 22 |
| inspections_before_first_accepted_mutation | 27 | 21 | -0.333333 | 8 / 13 / 6 |
| first_accepted_mutation_response_ordinal | 27 | 21 | -0.333333 | 8 / 13 / 6 |

The two direction-level values are first averaged within each task and arm. First-mutation measures remain missing unless both directions have an accepted mutation; no imputation is used.

## Snapshot and path interpretation

The snapshot tool was offered in all 96 M+Csnap first requests and was called zero times. No public trajectory contains stage S. Therefore 04C cannot decompose use of snapshot contents or attribute any path difference to retrieved context. It only describes behavior under optional tool availability.

Coarse path signatures collapse consecutive tool calls into I/M/C/K/S/O stages and are published only as aggregate counts. They preserve no tool arguments, request text, response bytes, source code, response IDs, or hidden evaluator details. Exact aggregates are in `PATH-SIGNATURES.json`.

## Scope and decision boundary

This analysis locates the observed bottleneck before authoritative commit under the frozen turn/token process. Every episode inspected, but recovery failures most often either never produced an accepted mutation or stopped after staging a mutation and before checking it; a smaller group passed a check but never attempted commit. That is a trajectory fact, not proof that extra budget, a batch patch, or snapshot consumption would cause success.

No forced snapshot use, rerun, new tasks, model call, core change, 04B edit, product-default change, batch patch, or confirmatory study is authorized or performed.
