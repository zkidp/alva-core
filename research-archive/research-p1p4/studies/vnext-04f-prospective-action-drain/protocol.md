# VNext-04F prospective comparison protocol

## Question

Does post-response action drain prospectively improve end-to-end recovery
completion relative to the frozen OLD host policy?

## Population and arms

Reuse all 96 frozen 04B case boundaries: 48 tasks × two directions. Run each
case once under OLD and once under DRAIN, for 192 episodes. These tasks are a
development set and are not independent confirmatory evidence.

Both policies use the exact frozen M-arm request bytes, public assignment,
history, native tools, `gpt-5.6-luna`, high reasoning, Responses adapter,
budget and 04A Minimal Iterative Recovery. Snapshot tooling is absent. Policy
labels and pair identities do not enter model input.

OLD uses the frozen 04B response loop. DRAIN uses the zero-model-qualified 04E
loop. Request admission and the inherited 120k overrun limitation are unchanged.
No context, budget formula, core, RecoveryContext, batch patch or evaluator is
changed.

## Execution

- case concurrency: 1;
- no retries, replacements or budget resets;
- no regenerated first request;
- retain every terminal outcome;
- raw requests, responses, tool records and workspaces remain private;
- a reproducible transport defect stops the wave for additive incident repair;
  ordinary model/task/budget/transport outcomes remain observed outcomes.

## Outcomes

Primary: final joint correctness. Average the two direction-level binary
outcomes within task and policy, then report DRAIN minus OLD for all 48 tasks.
No p-value, SESOI or confirmatory threshold is introduced.

Secondary: commit, budget exhaustion, accepted-mutation to check, successful
check to commit, received/dispatched/withheld calls, provider requests,
input/output/total tokens, tool calls, invalid integration, accepted stale
write and storage-safety evidence. Provider/token-caused withheld actions are
reported separately from wall/cancel/tool/conflict/malformed withholding.
