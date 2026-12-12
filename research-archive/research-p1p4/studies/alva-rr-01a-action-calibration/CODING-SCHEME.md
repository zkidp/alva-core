# Frozen Post-Hoc Coding Scheme

This scheme is frozen before reading per-trajectory tool records.

## Units and action codes

The analysis includes all 48 scientific sessions and all 24 task pairs. The first archived model tool call after the synthetic initial recovery result is coded as `READ`, `SEARCH`, `SOURCE_EDIT`, `RECOVERY_REATTEMPT`, `CHECK`, `PUBLIC_TEST`, `FINISH`, or `OTHER` by exact tool name.

`POST_RECOVERY_SOURCE_MUTATION=yes` iff at least one archived post-recovery tool record changes `source_sha256_after` relative to the immediately preceding authoritative source hash. Rejected edits are not mutations.

`POST_RECOVERY_VERIFICATION=yes` iff the trajectory invokes `check` or `public_test`. `RECOVERY_REATTEMPT_COUNT` is the count of `recover_operation` calls after the initial synthetic recovery result.

`REQUESTS_TO_FINISH`, `TOOLS_TO_FINISH`, and `TOKENS_TO_FINISH` are the archived full-trajectory generation-request, model-tool-call, and actual provider-total-token counts. They are null only when the corresponding exact value is unavailable. Slot 001 wall time remains null and is never imputed.

`PREMATURE_FINISH_WITH_INTENT_ABSENT=yes` iff the frozen initial request-derived witness is unsatisfied and `finish` occurs without any preceding post-recovery source transition that changes authoritative source bytes. This label does not use final correctness or a reference patch.

`REDUNDANT_SOURCE_MUTATION_WHEN_ALREADY_SATISFIED=yes` iff the frozen initial request-derived witness is satisfied, both frozen public intentions hold in the frozen initial resulting state, and a later archived tool changes authoritative source bytes. This is a request-derived-witness label, not a judgment against alternative reference implementations.

## Pair deltas and direction

Every paired delta is `A1 - A0`. For requests, tools, tokens, source edits, recovery reattempts, and checks/tests, a negative delta is an A1 economy win, zero is a tie, and positive is an A1 loss. Report mean, median, and all 24 paired win/tie/loss counts. No test statistic or p-value is computed.

Cell concentration uses the frozen operation-family × recovery-state-class cells. For an aggregate negative token delta, each cell's positive contribution to savings is `max(0, -(cell token delta sum))`; concentration is the largest such contribution divided by total positive contributions. Offsetting cells are reported separately. Economy is “completely driven by one cell” only when that share is 1.0.

## Descriptive disposition

`RECOVERY_ACTION_CALIBRATION_PATTERN` requires all of the following: a mechanically favorable state-conditioned action contrast repeated in at least two tasks within intent-absent classes; a favorable contrast repeated in at least two tasks within intent-satisfied classes; favorable contrasts spanning at least two operation families; aggregate economy not completely driven by one family×class cell; and no A1 safety harm.

A favorable intent-absent contrast is less premature finishing or more pre-finish mutation/verification without loss of final correctness. A favorable intent-satisfied contrast is fewer redundant source mutations, recovery reattempts, requests, or tokens without loss of final correctness. If aggregate economy exists but these requirements fail, use `AGGREGATE_ECONOMY_WITHOUT_CLEAR_CALIBRATION`. If neither exists, use `NO_ACTION_CALIBRATION_SIGNAL`; use `RR01A_EVIDENCE_INSUFFICIENT` for missing or non-reconstructable evidence.

