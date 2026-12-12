# E3 primary-endpoint classifier (frozen draft)

Status: **frozen draft v1, 2026-08-26.** This classifier MUST be locked
before fresh task authoring begins, so task construction cannot unknowingly
shape the metric. No E3 trajectory has been scored with it yet.

## Primary endpoint

```text
primary = sum(churn-category calls) inside the window
```

## Window

```text
start: first successful state-changing mutation call (class MUTATION, ok=true)
end:   first check_transaction PASS (ok=true) at or after start
```

Calls before the first successful mutation (initial planning/discovery) are
NOT churn; the window measures friction between "start editing" and "first
committable state". If no check PASS occurs, the window is undefined and the
run is reported separately (valid outcome, not a churn score).

## Churn categories (each call counts once)

1. DISCOVERY call in the window (inspection/read).
2. FAILED call (ok=false) in the window.
3. ABORT (`abort_transaction`) in the window.
4. CHECK FAIL (`check_transaction` with ok=false) in the window.
5. SUPERSEDED/REVERTED mutation: a successful mutation whose output revision
   is not reachable in the final committed state, or a mutation followed by
   an abort before commit.

## Frozen tool classification (baseline 41-tool surface + E3 HIGH op)

```text
DISCOVERY:
  inspect_body, inspect_change_impact, inspect_entity, inspect_function,
  inspect_module, inspect_project, inspect_schema_gaps, inspect_test,
  describe_capability, describe_construction, describe_operation,
  list_candidates, list_capabilities, resolve_entity, applicable_operations

MUTATION:
  add_call_arg, add_cap, add_field, add_function, add_param,
  add_record_field, append_step, change_field, construct_expression,
  create_binary, create_binding, create_block, create_call, create_if,
  create_literal, create_query, create_reference, rename_entity,
  replace_expression, set_effect, update_record_fields, migrate_signature

TRANSACTION:
  begin_transaction, check_transaction, commit_transaction,
  abort_transaction, preview_semantic_diff
```

`scripts/churn_classifier.py` implements this deterministically and is
self-tested on synthetic trajectories (no model runs).
