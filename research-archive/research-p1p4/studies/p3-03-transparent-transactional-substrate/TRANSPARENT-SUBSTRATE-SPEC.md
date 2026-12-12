# Transparent substrate specification

## Common model surface

Both arms expose only `revision`, `read`, `search`, `edit_exact`, `diff_bounded`, `check`, `test`, and `finish`. Tool names, descriptions, schemas, system prompt, public task, initial source, budgets, response-envelope validation, and completed-response action drain are arm-identical. No arm label or transaction vocabulary enters model input.

Every accepted `edit_exact` returns the same `post_edit_check` structure. An invalid intermediate source remains visible and repairable.

## S0

A revision-bound, uniquely matched exact patch is published as an ordinary source version. Path confinement and stale-revision rejection remain active.

## S1

The first accepted exact edit privately snapshots the current authoritative revision. Later exact edits modify that private staged tree. Reads, searches, diffs, checks, and tests use the visible staged tree without exposing its lifecycle.

`check` publishes a check-valid stage through compare-and-swap and an atomic version-pointer update. `test` performs the same gate before host-owned tests. `finish` performs the same gate and returns an ordinary structured failure instead of dropping invalid work.

If the authoritative base changes, the host may replay only the frozen exact patches, in original order, when every old text remains a unique match in its confined path and the replayed tree passes the ordinary check. It then publishes by CAS. Any failed match, check, integrity verification, or CAS returns `STALE_CONFLICT`; no semantic, task-specific, LLM, acceptance-assisted, or best-effort merge is allowed. A conflict stops the remaining old-state action tail.

The host seals the staged tree after each accepted edit. Out-of-band staged-byte changes fail with `STAGED_INTEGRITY_ERROR`. No failed publication changes authoritative source.
