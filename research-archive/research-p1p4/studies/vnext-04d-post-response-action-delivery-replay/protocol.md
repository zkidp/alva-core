# VNext-04D protocol

## Question

For each frozen 04B episode with a received-but-undispatched function call,
what happens when that exact call and its original arguments are delivered at
the exact post-response boundary, without another model request?

This is counterfactual developmental evidence. It does not revise 04B outcomes
or estimate the effect of a product policy that was not run prospectively.

## Inputs and population

- Original `VNEXT-04B-RESPONSES-EXECUTION.zip`, SHA256
  `d315ef171ec8eefae8c4a8861a1d092bab803f310622cec025bd37fc27715d71`.
- Frozen 04B private construction inputs, validated against the public private
  file manifest.
- Canonical core commit `6dfddceed84f5024d546f07c2f462557ecbb9360`
  and binary SHA256
  `5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba`.
- All and only the 93 operative episodes in which original raw response bytes
  contain one function call not represented by an executed tool row.

## Exact-state reconstruction

For each episode, instantiate the frozen native 04B `Episode` from its frozen
boundary. Replay every original provider usage receipt and every actually
dispatched tool call in response order. Require exact equality for each native
result and native record, the complete usage ledger, authoritative state, and
all workspace file hashes against the original ZIP.

Only after those checks pass may the final received call be considered. Its
name and arguments are parsed and validated against the exact first-request
tool schema. No argument is repaired, regenerated, or inferred.

## One-call delivery

Execute the one already-returned call through the frozen Episode dispatcher,
temporarily separating the completed provider request/token counters from the
dispatch admission check. Preserve tool-call, wall-clock, authority, semantic,
transaction, and malformed-input checks. Restore the original provider/token
ledger immediately after the call while retaining any metered tool calls.

Do not issue another provider request or execute a second returned call. There
is no retry, replacement, task selection, context modification, batch patch, or
budget reset. A commit call that succeeds receives the unchanged host final
verifier. Other calls are classified only by their direct native result.

## Reporting

Private evidence retains exact arguments, native results, reconstructed
transcript and scratch state outside Git. Public output contains identities,
coarse stage, acceptance/pass/success classification, error code, authority
change, and commit-only verifier result. It excludes request/response content,
arguments, source bytes, tool-call IDs, response IDs, hidden evaluator details,
and private native records.

Every denominator is 93 unless explicitly segmented. An executed inspection,
mutation, or check is not treated as task completion. A successful commit plus
joint verifier pass is direct evidence that the already-returned final action
would have completed that replayed episode under this one-call delivery rule.
