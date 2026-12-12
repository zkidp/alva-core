# P2-03R Source Action-Space Reachability Report

The operative common surface is mechanically complete for this frozen workload: **16/16 transitions are REACHABLE**. Each witness starts from the exact predecessor hash, performs every state change through the actual private P2-03 `Host.dispatch`, and passes compiler check, public tests, and the independent host evaluator. All 16 witness final trees are byte-equal to their frozen references.

## Tool semantics

- Existing `.alva` files: editable.
- Missing `.alva` path with `old_text=""`: created.
- Existing path with `old_text=""`: rejected with exact-match count 0.
- `alva.toml`: editable, so a created module can be declared.
- Expected source revision: enforced; stale hash returns a conflict.
- Delete: unavailable; an empty replacement leaves a zero-byte file.
- Rename/move: unavailable as an atomic operation and cannot remove the old path.

## Transition requirements

Four introduction steps add files: STORE-E01 adds two, STORE-E05 adds one, BUILD-E01 adds two, and BUILD-E05 adds one. All four also change the manifest. There are no deletion or rename steps. The other 12 transitions modify existing `.alva` files only.

## Frozen outcome correlation

- Reachable + both pass: 5
- Reachable + both fail: 8
- Reachable + S1 only: 2
- Reachable + S0 only: 1
- Unreachable cells: 0

This post-study correlation is descriptive and not causal.

## E01 trajectories

Across the eight primary/step-local E01 sessions, 4 attempted a source edit and 4 did not. There were 6 accepted and 0 rejected edit calls; no trajectory requested an operation that the surface could not express. All eight had a mechanically valid witness path. Full coarse counts are in the diagnostic JSON; no hidden reasoning or raw transcript is published.

## Decision

**A / ACTION_SPACE_COMPLETE.** The known delete/rename capability gaps are non-operative for these 16 transitions. P2-03 retains its bounded negative/mixed developmental interpretation. External-ledger superiority is not demonstrated, and P2-04 is not started.
