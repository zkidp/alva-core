# exp4/interface-architecture

Next phase after E3: an **architecture falsification tournament** that
head-to-head compares four agent-facing programming interfaces on fresh
tasks, before any further investment in the structured-mutation route.

```text
TEXT          raw source-text editing (patch/write)
TEXT+VERIFY   text editing under ALVA's semantic control plane
HYBRID        text default + optional semantic affordances
FULL-ALVA     current structured transactional mutation interface
```

## Documents

- `EXPERIMENT-A-PLAN.md` - the plan: design, arms, metrics, coordination
  metric, decision criteria, purity gates, cost.
- `ARM-DEFINITIONS.json` - exact tool surface per arm.
- `tasks/TASK-CARDS.md` - 12 fresh tasks (4 low / 4 mid / 4 high
  coordination burden) with verifier criteria and wrong-variant ideas.
- `HARNESS-CHANGES.md` - runner extension outline (text tools,
  text transactional lifecycle, text verification path, new metric
  script).

## P0 closures (2026-08-28 review)

1. TEXT arm now includes `check_project` (ordinary compiler feedback) --
   fair baseline: normal source editing + normal compiler feedback.
2. Tasks are pre-registered AFFORDANCE-APPLICABLE / AFFORDANCE-NEUTRAL;
   HYBRID affordance vocabulary covers the applicable set
   (`migrate_signature`, `rename_entity`, `set_effect`); HYBRID benefit is
   judged on applicable tasks with neutral tasks as negative control.
3. Round-trip / golden convergence gate (untouched text -> frozen baseline
   hash; canonical TEXT and FULL-ALVA solutions -> identical semantic
   state + verifier + diagnostics) required for all 12 tasks; text tools
   are path-allowlisted.
4. Pilot upgraded to 12 x 4 x 2 = 96 runs; decision table reframed as
   architecture SHORTLISTING (confirmatory E4 decides any pivot).
5. Interface-tax metrics added (static schema tokens, dynamic conversation
   tokens, tool-selection/argument-binding failures, edit payload).
   Primary coordination moderator fixed to dependent_sites; fan_out and
   affected_modules descriptive; LOW/MID/HIGH for stratification only.

## Status

- [x] Branch created (`exp4/interface-architecture`), Paper 1 / E3 frozen
  branch untouched.
- [x] Plan + arm definitions + 12 task cards drafted; 5 P0s closed.
- [x] CANONICALIZATION-FIX-01 (shared function-node constructor);
  CANO-01/02/03 regression tests pass; Experiment A binary frozen
  (alva-core `a2aff35`, binary `eeb8d437`, OCI `d0417b29`).
- [ ] Coordination metadata finalized as exact integers at authoring.
- [x] Task authoring A01-A04: fixtures + hidden verifiers + reference
  solutions + wrong variants (zero-model qualification, C1-style).
- [x] Round-trip / golden convergence gate PASS for A01-A04 (4/4 whole-graph
  hash equality on the new binary).
- [~] Harness in progress on isolated `alva-core` sibling branch: text
  tools, allowlist, transactional arm runtime, generated arm schemas, E3
  semantic adapter, and Luna Responses relay have offline tests; 12 x 4
  scripted rehearsal and execution freeze remain.
- [ ] Freeze arm surfaces / prompts / coordination metric / model.
- [ ] 96-run pilot (12 tasks x 4 arms x 2 reps); shortlisting decision per
  the pre-registered criteria.
- [x] A05-A08 (MID) and A09-A11 + A12R (HIGH) authoring + qualification.
- [x] 12/12 task pool qualified (A12-original retained as capability-gap
  evidence; TASK-SUBSTITUTION-AMENDMENT-01).

No model run has occurred on this branch.
