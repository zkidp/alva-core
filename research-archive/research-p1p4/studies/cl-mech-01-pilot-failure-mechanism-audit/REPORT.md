# CL-MECH-01 — ALVA/Python Pilot Failure-Mechanism Audit

Overall mechanism classification: `MIXED_MECHANISMS`.

This is a zero-model descriptive replay of the six frozen CL-PILOT-02 archives. It does not repair an edit, rerun a slot, prove causality, or support a language-superiority claim.

## First ALVA compile failures

| Task | Request | Cumulative tokens | Requests left | Token headroom | Category | Code | Returned to model |
|---|---:|---:|---:|---:|---|---|---|
| W02-1 | 19 | 146092 | 5 | 93908 | NAME_RESOLUTION | E_MODULE_002 | false |
| W02-2 | 23 | 209733 | 1 | 30267 | PARSER_SYNTAX | E_PARSE_001 | false |

W02-1 first became invalid when an export named an as-yet undefined function. Later edits changed the failure to `E_PARSE_001`; that later parser diagnostic was delivered after all three edits, but the first `E_MODULE_002` diagnostic was not. W02-2's only edit produced `E_PARSE_001` and no check diagnostic was returned to the model.

## Exact accepted-edit replay

| Slot | Edit | Request | File | Declaration | In slice | Check | Diagnostic | Returned originally |
|---|---:|---:|---|---|---|---|---|---|
| CLP02-W02-1-ALVA | 1 | 19 | `src/model.alva` | `module:exports` | false | FAIL | NAME_RESOLUTION / E_MODULE_002 | false |
| CLP02-W02-1-ALVA | 2 | 20 | `src/model.alva` | `fn:missing_dependency` | false | FAIL | PARSER_SYNTAX / E_PARSE_001 | true |
| CLP02-W02-1-ALVA | 3 | 21 | `src/engine.alva` | `fn:run_build` | true | FAIL | PARSER_SYNTAX / E_PARSE_001 | true |
| CLP02-W02-1-PYTHON | 1 | 11 | `pybuild/model.py` | `fn:topological_order` | true | PASS | — | false |
| CLP02-W02-2-PYTHON | 1 | 12 | `pybuild/engine.py` | `fn:load_packages` | true | PASS | — | false |
| CLP02-W02-2-PYTHON | 2 | 13 | `pybuild/engine.py` | `fn:build` | true | PASS | — | false |
| CLP02-W02-2-ALVA | 1 | 23 | `src/engine.alva` | `fn:validate_target_parts` | false | FAIL | PARSER_SYNTAX / E_PARSE_001 | false |
| CLP02-W02-3-ALVA | 1 | 19 | `src/model.alva` | `module:exports` | false | FAIL | EFFECT_CONTROL_FLOW / E_DIAG | false |
| CLP02-W02-3-ALVA | 2 | 20 | `src/model.alva` | `fn:state_label` | false | PASS | — | false |
| CLP02-W02-3-ALVA | 3 | 23 | `src/model.alva` | `fn:state_from_label` | false | PASS | — | false |
| CLP02-W02-3-PYTHON | 1 | 12 | `pybuild/engine.py` | `fn:build` | true | PASS | — | false |

All 11 accepted edits replayed with the original revision and exact bytes. Every replayed revision and final source matched the frozen trajectory. Python's first accepted edit was check-valid in all three tasks; W02-2 then made one additional check-valid repair edit, and all three Python trajectories closed with check/test PASS. This is descriptive reference replay, not superiority evidence.

## Repair windows

| Slot | First edit request | Requests left | Headroom before/after | Later model turns | Later checks/tests | Later accepted edits | Diagnostics delivered |
|---|---:|---:|---:|---:|---:|---:|---:|
| CLP02-W02-1-ALVA | 19 | 5 | 109906 / 93908 | 4 | 1 / 0 | 2 | 1 |
| CLP02-W02-1-PYTHON | 11 | 13 | 215975 / 210653 | 3 | 1 / 1 | 0 | 0 |
| CLP02-W02-2-PYTHON | 12 | 12 | 207004 / 198835 | 5 | 1 / 1 | 1 | 0 |
| CLP02-W02-2-ALVA | 23 | 1 | 50712 / 30267 | 1 | 0 / 0 | 0 | 0 |
| CLP02-W02-3-ALVA | 19 | 5 | 103887 / 87497 | 4 | 0 / 0 | 2 | 0 |
| CLP02-W02-3-PYTHON | 12 | 12 | 210996 / 204890 | 3 | 1 / 1 | 0 | 0 |

## W02-3 ALVA behavior

The final source compiled and retained B1–B11 and C1–C11, but none of the six independently replayed W02-3 requirement subcases passed.

| Subcase | Requirement family | Status | Non-writing | Decision parity |
|---|---|---|---|---|
| cold | COLD_PREVIEW | FAIL | false | false |
| cached | CACHED_RESTART | FAIL | false | true |
| config | CONFIG_INVALIDATION | FAIL | false | false |
| source | SOURCE_INVALIDATION | FAIL | false | false |
| legacy | LEGACY_STATE | FAIL | false | false |
| cycle | CYCLE_FAILURE_NON_WRITING | FAIL | false | false |

## Bounded mechanism interpretation

- W02-1: `CODE_CONSTRUCTION_GAP, LATE_ACTION_REPAIR_WINDOW_GAP`
- W02-2: `CODE_CONSTRUCTION_GAP, LATE_ACTION_REPAIR_WINDOW_GAP`
- W02-3: `LATE_ACTION_REPAIR_WINDOW_GAP, BEHAVIORAL_REQUIREMENT_GAP`

These labels describe compatible evidence, not proven causes. Late action is present in all three ALVA trajectories; persistent construction failure distinguishes W02-1/2, while W02-3 reaches a compiling, regression-preserving but behaviorally incomplete state.

## Next research node — B

Design, but do not execute, a staged-checked-edit study: keep the same source authority, tasks, model, budget, tools, and acceptance, while delivering an ordinary check result immediately after each accepted edit before the next edit. It must not auto-repair or block a necessary follow-up edit merely because an intermediate multi-edit state is invalid. W02-3 remains a behavioral control.
