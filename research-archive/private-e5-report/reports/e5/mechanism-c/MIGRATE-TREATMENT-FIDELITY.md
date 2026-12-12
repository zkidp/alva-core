# C0 — migrate_signature Treatment-Fidelity Diagnostic

**Label:** `EXPLORATORY / POST-CONFIRMATORY`

**Record:** `E5_MIGRATE_TREATMENT_FIDELITY_01`

**Scope:** all 40 formal `migrate_signature` tasks.

**Method:** for each task, the canonical invocation arguments were derived from the frozen operative TEXT reference only (module, function, added `i64` parameter name, integer call-site argument). The operation was then executed on a disposable copy of the frozen fixture through the frozen executor implementation `simulation/e5_harness_tools.py::op_migrate_signature`, with the pinned ALVA runtime (`/srv/alva/runtime/alva`, SHA-256 `eeb8d437...`). No model call, no trajectory, and no outcome information was used to choose arguments; no frozen artifact was modified.

## C0.1 Mechanical reproduction results

| Metric | Value |
| --- | ---: |
| Tasks exercised | 40 |
| Canonical invocations planned | 60 |
| Invocations `ok` | 0 |
| Invocations `rejected` | 60 |
| Tasks with ≥1 ok invocation | 0 |
| Tasks whose workspace passed the frozen verifier after canonical ops | 0 |
| Root cause: parameter insertion failure | 40 / 40 |

Examples of canonical invocation arguments that were rejected (identical to the reference solution's required change):

| Task | Invocation | Rejection |
| --- | --- | --- |
| C105 | `job.acquire_job` add param `limit (prim i64)`, arg `1` at 2 call sites | `could not add parameter to acquire_job` |
| C106 | `instance.activate_instance` add param `limit`, arg `1` | `could not add parameter to activate_instance` |
| C110 | `migration.upgrade_schema` add param `limit`, arg `1` | `could not add parameter to upgrade_schema` |
| C152 | `authsession.grant_session` add `limit` arg `1`; `authsession.revoke_session` add `offset` arg `0` | both: `could not add parameter to <fn>` |

## C0.2 Root-cause classification

| Root cause | Tasks |
| --- | ---: |
| `module_path_resolution_failure` | 0 |
| `target_function_resolution_failure` | 0 |
| `parameter_insertion_failure` | 40 |
| `call_site_discovery_failure` | 0 |
| `call_site_update_failure` | 0 |
| `schema_executor_contract_mismatch` | 0 (planned) |
| `unsupported_fixture_pattern` | 0 |
| `operation_ok_not_convergent` | 0 |
| `functional` | 0 |

Executor implementation root cause (from the frozen source):

```python
if f"(param {param} (prim i64))" not in segment:
    if "(params" not in segment:
        raise ConfinementError(f"function has no params section: {function}")
    segment = segment.replace(
        "(params\n", f"(params\n      (param {param} (prim i64))\n", 1
    )
    if f"(param {param} (prim i64))" not in segment:
        raise ConfinementError(f"could not add parameter to {function}")
```

The insertion matches a multi-line `(params\n ... )` layout, but every formal migrate fixture declares parameters inline, e.g. `(params (param item Job))`. The replacement therefore never fires and every canonical invocation raises `could not add parameter to <fn>` before any mutation occurs. The later call-site regex `(\(call\s+<fn>\s+\(ref\s+\w*\))(\))` was never reached in the canonical reproduction because parameter insertion always failed first.

This is an executor/harness implementation defect, independent of model behavior. It explains the live-run observation that `migrate_signature` was attempted in 120/120 HYBRID sessions (median first attempt at turn 5) with only 6 `ok` calls: the few successes occurred only where the trajectory had already produced a text layout the executor could handle.

## C0.3 Verdict

> **`SYSTEMATIC_EXECUTOR_DEFECT`**

The migrate_signature semantic route was not meaningfully delivered as an executable affordance in the frozen E5 run. This does not invalidate the frozen deployed-interface comparison (TEXT vs HYBRID as deployed), but it prohibits any claim that E5 cleanly tested a functioning `migrate_signature` affordance, and it forbids attributing the family's small HYBRID advantage to successful semantic adoption.

Per protocol: no repair was made, no model session was rerun, and no frozen artifact was changed.
