# E4R layer 5 (POST-HOC EXPLORATORY) — repaired-task failure coding

> Status: **POST-HOC EXPLORATORY** — not pre-registered; does not change
> the E4R freeze (15/32). Basis: frozen archive `3f9bc340...` +
> repaired authoring artifacts.

## Method

17 failed E4R cells (A03-FULL 2, A08 7, A11 8). Evidence per cell:
recorded verifier output/reason, full tool sequence, and representative
final text states. Taxonomy A-F (A verifier/task bug · B prompt
comprehension · C systematic ALVA-syntax difficulty · D shared tool-surface
gap · E checker/verifier semantic mismatch · F repeated wrong strategy).

## Findings

### A03 FULL_ALVA x2 (MAX_TOOL_STEPS, FINAL_STATE_NOT_READY) — D/F

Both FULL cells built the `inc` helper via AEP operations
(add_function/add_param/create_*/append_step/replace_expression) but never
reached `commit_transaction` within 32 steps (multiple abort/begin cycles,
final `check_transaction` without commit). The repaired checkspec is fine:
TEXT/TEXT_VERIFY/HYBRID passed 6/6. Classification: tool-surface friction
on the 42-op surface + step cap (D/F). No verifier mismatch.

### A08 x7 — C/F (text-family x6), D/F (FULL r1)

- TEXT/TEXT_VERIFY/HYBRID (6 cells): repeated write_file -> check_project
  loops to MAX_TOOL_STEPS; the model attempted multiple record-construction
  syntaxes for the (empty) Config record — `(flag 1)`, `(field flag 1)`,
  `(flag (lit i64 1))`, `(record Config 1)`, `(fields (flag 1))` — none of
  which compile; final state was invalid or the program was replaced by a
  `test` stub (A08-TEXT-r1), so the verifier returned FINAL_STATE_NOT_READY.
  Classification: C (Luna record-construction syntax on an empty record) +
  F (repeated wrong strategy, eventual program replacement).
- FULL_ALVA r1: MAX_TOOL_STEPS; add_field then ~20 construct_expression
  calls, never committed (D/F). FULL r2 PASSED (1/8) using the structured
  surface.

### A11 x8 — A/B (text-family x6), D/F (FULL x2)

- TEXT/TEXT_VERIFY/HYBRID (6 cells): MODEL_FINAL FAIL, verifier
  `core.new_request has [], expected [1]` in every cell. The model adds the
  `timeout` field and a `timeout` parameter, wiring
  `(timeout (ref timeout))` in the constructor (A11-TEXT-r1), and updates
  both consumers. It never writes the literal `1` because the authoritative
  statement says only "set it in the constructor" and does not specify the
  value. The repaired checkspec still requires literal 1. This is a
  **remaining statement/checkspec under-specification** (A/B): the required
  value is not derivable from the frozen statement, and behavior is uniform
  across 8/8 cells (and was identical in the original E4).
- FULL_ALVA x2: MAX_TOOL_STEPS / FINAL_STATE_NOT_READY (D/F), never
  committed; the constructor-literal issue would additionally apply.

## Summary

```text
A03-FULL x2   : D/F (tool-surface + step cap; checkspec fine)
A08 x7        : C/F x6 (syntax + repeated wrong strategy),
                D/F x1 (FULL r1, step cap)
A11 x8        : A/B x6 (statement under-specifies constructor value),
                D/F x2 (FULL, step cap)
```

## Decisions flagged (not taken here)

- A11: the frozen statement ("set it in the constructor") does not
  determine the value 1 the checkspec requires. Per the repair policy
  (statement authoritative, only fixtures/checkspecs/references repaired),
  either the checkspec must be relaxed (any constructor value) or the
  statement/checkspec pair must be revisited by the user. Neither change is
  made in this record.
- A08: empty-record construction syntax appears to be a genuine model
  knowledge gap; no repair proposal is made here.

## Boundaries

- POST-HOC EXPLORATORY: no shortlisting decision, no rerun, no amendment.
- E4R freeze (15/32) is unchanged.
