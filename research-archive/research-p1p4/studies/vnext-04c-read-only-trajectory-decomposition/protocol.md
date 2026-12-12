# VNext-04C: read-only trajectory decomposition

04C is an additive, zero-model, descriptive analysis of the completed 04B
Responses execution. It does not modify or replay 04B, reconstruct substitute
trajectories, send provider requests, change outcomes, or select tasks.

## Controlling source

The sole per-request/per-tool source is the original private archive:
`parent(NEW_PRIVATE_EVIDENCE)/VNEXT-04B-RESPONSES-EXECUTION.zip`, SHA256
`d315ef171ec8eefae8c4a8861a1d092bab803f310622cec025bd37fc27715d71`.
The archive must contain exactly the 10,853 files and hashes frozen in the 04B
public evidence manifest. The sibling historical directory
`vnext-04b-execution/` and its frozen manifest/archive must also verify, but its
request contents are not joined into the operative trajectory analysis.

04B public summaries are used only as independent reconciliation targets. They
are never used to infer a request, response, tool call, argument, or trajectory.
The analysis reads JSON and raw response bytes directly inside the ZIP without
extracting or rewriting it.

## Frozen population and outcomes

Retain all 192 operative episodes, 48 tasks, two directions, and both arms.
Joint correctness and obligation outcomes are the frozen host evaluation. A
commit is not independently re-labelled. Uncommitted private staging is not an
authoritative final outcome and is not evaluated as if committed.

For each episode derive only an allowlisted feature projection:

- identity: ordinal, task, family, direction, arm, control;
- terminal, committed, frozen joint/obligation class;
- provider attempts, metered tool calls, known tokens and wall time;
- tool-stage counts and first response ordinals for inspection, attempted and
  accepted mutation, successful check, and commit;
- function calls received in original response bytes versus calls actually
  dispatched; received-but-undispatched calls are classified only by coarse
  stage and remain tied to the frozen post-response budget gate;
- accepted/rejected mutation counts, transaction-check counts, and error-code
  counts;
- initial-recovery/control label and snapshot-call count;
- collapsed stage-path signature over `I` inspection, `M` mutation attempt,
  `C` transaction check, `K` commit, `S` snapshot, and `O` other.

No tool arguments, request/response bodies, response IDs, source code, hidden
evaluator predicates, reference programs, or native histories enter public
outputs. Exact raw tool-name sequences are not published. Stage signatures are
aggregated; episode projections contain only the collapsed coarse signature.

## Decomposition

Report a fixed stage funnel for every arm and family: started, inspection,
mutation attempted, mutation accepted, check attempted, check passed, commit
attempted, committed, joint correct. Counts retain a denominator of 96 per arm
and 16 per family/arm.

Every non-joint episode receives exactly one terminal-stage class using the
last achieved stage: no mutation attempt; mutation attempted but none accepted;
accepted mutation without check; checked without successful check; successful
check without commit attempt; commit attempted but not committed; committed but
not joint-correct. Report obligation class separately so an XOR outcome is not
misrepresented as storage partial write or a bad commit.

For each task, average its two frozen directions within arm, then compute
M+Csnap minus M for attempts, tool calls, tokens, accepted mutations,
inspections before first accepted mutation, and first accepted-mutation response
ordinal. Missing first-mutation measures remain null and are compared only when
both arm means exist; denominators are explicit. No p-value, threshold, causal
claim, equivalence claim, or outcome-conditioned subset is introduced.

04C reports snapshot availability and zero observed calls as delivered. It does
not estimate the effect of reading snapshot content. It does not start a forced
use rerun, new task generation, batch patch, product rollout, or confirmatory
study.
