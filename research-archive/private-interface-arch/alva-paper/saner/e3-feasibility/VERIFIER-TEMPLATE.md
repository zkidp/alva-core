# Hidden verifier template (E3 candidates)

Status: **template v1.1 (2026-08-27); implemented in
`alva-core/tests/e3/qualify/hidden_verifier.py`.**

## Host-side procedure (zero-model)

Run against the COMMITTED authoritative store of a candidate fixture:

1. `alva project check <alva.toml>` ALWAYS -- whole-program semantic check
   (reads the authoritative store when present). E3 mandate; not a toggle.
2. Structural checks from the candidate checkspec via the agent protocol
   (`begin_transaction` + `inspect_function`), parsed deterministically from
   the body tree.
3. `build_test: true` runs the FROZEN command
   `alva build <alva.toml> --out-dir <scratch> --test`; `false` skips it.
   No candidate may claim `build_test: true` unless this command passes.
4. No-unrelated-changes: every function NOT in `allowed_touched` must have
   a revision identical to the pristine baseline (content-addressed
   identity), supplied by the harness as `baseline.json`.

## Checkspec schema

```json
{
  "build_test": false,
  "allowed_touched": ["m01.compute", "m01.run"],
  "structural": [
    {"kind": "has_param", "function": "m01.compute", "param": "retries",
     "type": "(prim i64)"},
    {"kind": "call_arg_count", "function": "m01.run",
     "call_name": "compute", "args": 2},
    {"kind": "call_arg_literal", "function": "m01.run",
     "call_name": "compute", "arg_index": 1, "value": "1"},
    {"kind": "body_literal_value", "function": "n01.fee", "value": "20"},
    {"kind": "entity_exists", "entity": "n03.helper2"},
    {"kind": "entity_absent", "entity": "n03.hlp"},
    {"kind": "function_effect", "function": "n04.save", "effect": "io"},
    {"kind": "body_call_count", "function": "n05.run", "call_name": "helper",
     "count": 1},
    {"kind": "body_call_exists", "function": "n05.run", "call_name": "helper"},
    {"kind": "body_literal_at", "function": "n06.fee", "index": 0,
     "value": "20"},
    {"kind": "body_literal_values", "function": "n08.pair",
     "values": ["5", "3"]},
    {"kind": "body_step_count", "function": "n11.run", "count": 2},
    {"kind": "body_contains_kind", "function": "n09.choose", "node_kind": "if"}
  ]
}
```

Supported check kinds:

- `has_param`: function has a parameter with the exact name and type display
  (e.g., `(prim i64)`).
- `call_arg_count`: every call to `call_name` in `function` has exactly
  `args` arguments (each argument is one `args:` group in the body tree).
- `call_arg_literal`: the `arg_index`-th argument of every such call is a
  literal with exactly `value`.
- `body_literal_value`: the first body literal of `function` equals `value`.
- `entity_exists` / `entity_absent`: the named function entity is
  resolvable / not resolvable (rename tasks).
- `function_effect`: the function's declared effect is exactly
  `pure` or `io`.
- `body_call_count` / `body_call_exists`: count / presence of calls to
  `call_name` inside `function`.
- `body_literal_at` / `body_literal_values`: the `index`-th literal (or the
  full ordered literal list) of `function`'s body.
- `body_step_count`: number of `steps:` groups in `function`'s body.
- `body_contains_kind`: the body contains a node of the given kind (e.g.,
  `if`).

## Wrong-variant policy

Each candidate ships 2+ deliberately-wrong variants that still commit; the
verifier must reject them. Variants never rely on a type error to fail
(that would test the checker, not the verifier). Variants may also pass all
positive checks but touch an unrelated function -- the no-unrelated-changes
gate must reject them (covered by N01-W3 / N02-W3).

## Pilot results (2026-08-27)

M01, M02, N01, N02 all qualified: reference LOW sequence commits and passes
the verifier; wrong variants (including unrelated-modification W3s)
rejected. Verifier v1.1 with 12 typed predicates + untouched gate.
