# C1 candidate task pool (E3, Paper 1)

Status: **C1b COMPLETE (2026-08-27).** All 24 candidates (12 matched, 12
neutral) are authored and zero-model QUALIFIED: every reference LOW sequence
commits and passes its hidden verifier; every wrong variant (50 total) is
rejected; every candidate's non-allowed functions keep baseline revisions.
No model runs; no LLM difficulty probes. Verifier v1.1 adds 12 typed
predicates + the no-unrelated-changes gate.

## Operation the matched group targets

**Parameter-addition signature migration**: add one typed parameter to a
target function and append the SAME typed literal argument to every
applicable caller (module-scoped; qualified `module.fn` from anywhere,
unqualified calls inside the target module). Matched tasks must be exactly
this intent. Parameter deletion/reordering, caller-specific argument
expressions, and body rewiring are OUT of scope.

## Hard exclusions

- t01-t08, the FORMAL-72 suite, the published CONFIRMATORY-01 suite.
- Any task whose solution needs program semantics the HIGH operation cannot
  express as a composition of LOW primitives.

## Structural balance (static, outcome-independent; frozen at C1)

| axis | matched (M01-M12) | neutral (N01-N12) |
|---|---|---|
| touched functions (avg) | 2.3 | 2.2 |
| modules (avg) | 1.3 | 1.1 |
| call depth (max) | 0-1 | 0-1 |
| expected mutation count (avg) | 3.6 | 3.3 |
| code size LOC (avg) | 52 | 50 |

Individual rows below; final selection will trim to balance matched/neutral
per axis before freeze.

## Matched candidates (parameter-addition signature migration)

| ID | title | target / param | callers | type | mutations | verifier core checks |
|---|---|---|---|---|---|---|
| M01 | add retries to compute | m01.compute / retries | 1 (m01.run) | i64 | 3 | has_param, call_arg_count=2, call_arg_literal=1 |
| M02 | add suffix to render | m02.render / suffix | 2 (greet, farewell) | string | 4 | has_param, 2x call_arg_count=2, 2x call_arg_literal=. |
| M03 | add enabled to emit | m03.emit / enabled | 3 (one fn) | bool | 5 | has_param, call_arg_count=3, literal=true |
| M04 | add retries to noop | m04.noop / retries | 0 | i64 | 2 | has_param; no caller checks |
| M05 | add factor to apply | m05.apply / factor | 1 nested | i64 | 3 | has_param, nested call_arg_count=2 |
| M06 | add tag to render | m06.render / tag | 1 cross-module qualified | string | 3 | has_param, qualified call_arg_count=2 |
| M07 | add depth to dump | m07.dump / depth | 1 with 2 existing args | i64 | 3 | has_param, call_arg_count=3 |
| M08 | add marker to pack | m08.pack / marker | 2 (two fns) | bytes | 4 | has_param, 2x call_arg_count=2, literal hex |
| M09 | add prefix to fmt | m09.fmt / prefix | 1 (other module calls m09.fmt) | string | 3 | has_param, qualified call_arg_count=2 |
| M10 | add retries to save | m10.save / retries | 4 (three fns) | i64 | 6 | has_param, 4x call_arg_count=2 |
| M11 | add suffix to join | m11.join / suffix | 2 mixed (unqualified + qualified) | string | 4 | has_param, 2x call_arg_count=2 |
| M12 | add limit to scan | m12.scan / limit | 1 nested 2-deep | i64 | 3 | has_param, nested call_arg_count=2 |

Each M candidate's LOW canonical sequence is:
`inspect caller fn(s) -> find call rev(s) -> add_param(target, name, type) ->
create_literal(type, value) -> add_call_arg(call, arg)` (per caller), then
`check_transaction` + `commit_transaction`.

## Neutral candidates (structurally matched; op provides no abstraction)

| ID | title | LOW sequence sketch | mutations | verifier core checks |
|---|---|---|---|---|
| N01 | raise fee constant | inspect block -> create_literal(20) -> replace_expression | 2 | body_literal_value=20 |
| N02 | raise two constants | 2x (create_literal + replace_expression) | 4 | body_literal_value 200, 5 |
| N03 | rename helper | rename_entity(hlp -> helper2) | 1 | body ref name / export updated |
| N04 | mark fn io | set_effect(fn, io) | 1 | view shows [io] |
| N05 | add helper + call | create_call + add_function + append_step | 3 | new fn exists; caller step added |
| N06 | two literals in one fn | 2x (create_literal + replace_expression) | 4 | body_literal_value both |
| N07 | change call arg value | create_literal + replace_expression(arg pos) | 2 | call_arg_literal new value |
| N08 | swap two constants | 2x (create_literal + replace_expression) | 4 | body_literal_value swapped |
| N09 | add branch to fn | create_if + replace body | 2 | body contains if node |
| N10 | change two call args | 2x (create_literal + replace_expression) | 4 | call_arg_literal both |
| N11 | append literal step | create_literal + append_step | 2 | body step count + literal |
| N12 | change three literals | 3x (create_literal + replace_expression) | 6 | body_literal_value x3 |

## Qualification status (2026-08-27)

**ALL 24 QUALIFIED.** Per-candidate records in
`alva-core/tests/e3/candidates/QUALIFICATION-RECORD.jsonl` (24 lines).
Next: D (SESOI + sample-size freeze + final selection rule).

## Wrong-variant policy (per candidate)

Every candidate carries 2 deliberately-wrong LOW sequences that still
COMMIT (so the verifier, not the type checker, is what rejects them):
wrong literal value/type, missing caller migration (when it type-checks),
wrong param name/type, partial change, or no change. Qualification requires
each to be rejected by the hidden verifier.
