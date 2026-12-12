# Candidate task inclusion criteria (C1)

Status: **C1 active (2026-08-27).** Candidate pool is 20-24 tasks
(matched/neutral roughly half each); final selection and freeze happen only
after qualification and SESOI/n analysis.

## Hard exclusions

- No task from t01-t08, the FORMAL-72 suite, or the published
  CONFIRMATORY-01 suite.
- No task whose solution requires program semantics that the HIGH compound
  operation cannot express as a composition of LOW primitives.

## Requirements

1. Single small codebase fixture, frozen before any model run.
2. Task statement is intent-level and does not name the compound operation.
3. Hidden verifier writable on the host: task-specific structural checks +
   `project check` + `build --test`, validated against a reference solution.
4. **Matched** is defined NARROWLY: the task's semantic intent must be
   exactly *parameter-addition signature migration* -- add one typed
   parameter to a target function and pass the same typed literal at every
   applicable caller (module-scoped; qualified `module.fn` calls anywhere,
   unqualified calls inside the target module). Tasks needing parameter
   deletion/reordering, caller-specific argument expressions, or body
   rewiring are NOT matched; they are out of scope entirely.
5. **Neutral** tasks must be structurally matched to the matched group on
   static, outcome-independent properties: touched functions, modules, call
   depth, expected mutation count, and code size (LOC). The classification
   (matched/neutral) is made from task definitions before any run, and the
   structural metadata is frozen at C1.
6. Balanced matched/neutral groups; enough tasks for the planned n
   (48 or 64 runs) after SESOI analysis.
7. Baseline (LOW arm) feasibility: the task is completable through existing
   primitives within the pinned timeout/token budget (zero-model
   qualification: deterministic LOW canonical sequence must reach commit).

## Qualification rules (zero-model only)

- Every candidate ships with a reference solution AND a hidden verifier.
- The reference solution must pass the verifier.
- Deliberately-wrong variants (e.g., one caller not migrated, wrong literal
  type, param not added) must be REJECTED by the verifier.
- Qualification runs the deterministic LOW canonical sequence (no model);
  LLM "difficulty probes" are forbidden because they would contaminate the
  fresh suite.

- Final task-suite selection/freeze: after qualification + SESOI/n.
- Any model run: not authorized.
