# E4 outcome analysis (pre-registered shortlisting layers 1-4)

> Date: 2026-08-29 · Status: **ANALYSIS_FROZEN (layers 1-4)**
> Raw evidence basis: `formal-raw-freeze/` (archive
> `e4-formal-raw-e9ab8f4d...tar.zst`, freeze commit `0da500b`).
> Analysis reads only the frozen raw tree (295/295 files SHA-verified
> against `SHA256SUMS`); analysis unit is the **task** (12 task-arm cells
> per arm, 2 reps each), not 96 iid runs.

## Documents

1. `E4-ANALYSIS-01-CORRECTNESS.md` — overall arm rates, matrix,
   APPLICABLE/NEUTRAL, LOW/MID/HIGH, task-level paired contrasts.
2. `E4-ANALYSIS-02-TERMINATION.md` — MODEL_FINAL / MAX_TOOL_STEPS by arm,
   task, correctness.
3. `E4-ANALYSIS-03-COST.md` — all / PASS-only / FAIL-only, cost per
   successful run, prompt/cache/completion/turns/wall/schema tax.
4. `E4-ANALYSIS-04-ADOPTION.md` — HYBRID semantic-affordance adoption
   (attempted / successful / op / order / verifier conditional), neutral
   unexpected adoption.
5. `E4-ANALYSIS-05-FAILURE-CLUSTER-POSTHOC.md` — **POST-HOC EXPLORATORY**:
   classification of the A03/A06/A08/A11 0/8 cluster (32 cells).

JSON counterparts of each layer and the frozen analysis script
(`e4-outcome-analysis.py`) are in this directory.

## Scope boundary

Layers 1-4 are the pre-registered shortlisting analysis. Layer 5 is the
post-hoc qualitative failure coding of A03/A06/A08/A11, explicitly labeled
`POST-HOC EXPLORATORY`.

## Standing caveats (frozen)

- 12 MAX_TOOL_STEPS cells are valid observations; they are all verifier
  FAIL and are never merged with MODEL_FINAL cells.
- Final workspace state trees were not persisted (0/96); verifier outputs
  are recorded per cell. `FINAL-STATE-REPLAY-CROSSCHECK` is a separate
  post-freeze robustness gate, not a precondition of this analysis.
- No inference of causality is made from these descriptive layers.
