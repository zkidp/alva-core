# Checkpoint HIGH: A09-A11 authoring + zero-model qualification; A12 HOLD

Status: **A09/A10/A11/A12R PASS (4/4); A12-original retained as a
capability-gap record (TASK-SUBSTITUTION-AMENDMENT-01.md). Zero model
calls; Experiment A binary `eeb8d437...`
(alva-core `a2aff35`).**

## Per-task results (cross-module)

| Task | Affordance | Coordination (exact, from fixture) | Baseline | TEXT PASS | FULL PASS | Wrong variants | Convergence | Check parity | Cross-module capability |
|---|---|---|---|---|---|---|---|---|---|
| A09 rename across modules | rename_entity | fan_out 4 / modules 2 / dependent_sites 4 | PASS | PASS | PASS | 2/2 | **PASS** | PASS | **PASS** |
| A10 API evolution (4 callers, 2 modules) | migrate_signature | fan_out 4 / modules 3 / dependent_sites 5 | PASS | PASS | PASS | 2/2 | **PASS** | PASS | **PASS** |
| A11 data-model propagation | NEUTRAL | fan_out 5 / modules 2 / dependent_sites 6 | PASS | PASS | PASS | 2/2 | **PASS** | PASS | N/A |
| A12R guard/policy propagation | NEUTRAL | fan_out 4 / modules 3 / dependent_sites 5 | PASS | PASS | PASS | 2/2 | **PASS** | PASS | N/A |

Cross-module capability qualification (HIGH-specific):

```text
A09 rename_entity cross-module capability      PASS
    core.emit -> core.publish: definition renamed, export surface updated,
    all four app callers updated (old symbol absent via entity_absent,
    new symbol present in every caller), whole-graph hash TEXT==FULL.
A10 migrate_signature cross-module capability  PASS
    core.save + retries param: all four callers in app1/app2 migrated
    (arity + literal checks), whole-graph hash TEXT==FULL.
A11 neutral                                 N/A
```

Wrong variants: A09 covers missed caller + renamed-wrong-function; A10
covers missed-entire-module (app2) + wrong-arg-value; A11 covers
consumers-unchanged + wrong-field (type error). All rejected.

## A12-original - capability gap (retained as evidence, not patched)

The original A12 task class (change a function parameter's type from i64
to str and fix cross-module call sites) is **not expressible in the
current FULL-ALVA operation set**:

```text
- parameter type is a SLOT of the param node; the AEP operation set has no
  op that mutates a slot's children (change_field only sets fields)
- parameter revisions are not exposed by inspect_function, so even a
  field-level workaround is not addressable
- there is no remove/replace-param or replace-type op
```

Per the review decision (TASK-SUBSTITUTION-AMENDMENT-01.md), A12-original
is retained as architectural capability-gap evidence and is NOT part of
the behavioral tournament. Its replacement **A12R** (cross-module
guard/policy propagation) passed the zero-model FULL-surface capability
probe and then the full HIGH checkpoint (converged, parity, wrong variants
rejected).

## A12R (replacement) - cross-module guard/policy propagation

```text
3 modules (core, app1, app2)
1 core predicate (core.check) + 4 dependent guard sites (guard1..guard4)
policy change: (>= x 1) -> (>= x 0) propagated to all 5 sites
coordination: fan_out 4 / modules 3 / dependent_sites 5 / HIGH / NEUTRAL
wrong variants: only-core-updated; app2 missed
verifier: body_literal_values [0] at all 5 sites
```

The FULL path uses only existing ops (inspect + create_reference /
create_literal / create_binary / replace_expression), no new semantic
operation, and no change to the HYBRID affordance vocabulary.

## Records

```text
tasks/authoring/high/QUALIFICATION-RECORD.json
tasks/authoring/high/CONVERGENCE-RECORD.json
```

## Commit lineage

```text
alva-core experiment binary source:    a2aff35ace5b853b4ba8a7190ffc708833c5faeb
alva-research-private protocol/task:   (this checkpoint commit)
```

## Summary gates (A09-A11 + A12R)

```text
baseline import identity             4/4 PASS
canonical TEXT verifier              4/4 PASS
canonical FULL verifier              4/4 PASS
whole-graph TEXT<->FULL convergence  4/4 PASS
checker diagnostic parity            4/4 PASS
unmodified fixtures rejected         4/4 PASS
wrong variants rejected              8/8 PASS
coordination metadata                exact integers
zero model calls
```

## 12/12 task freeze status

The full tournament pool is now 12/12 qualified (A01-A11 + A12R;
A12-original retained as capability-gap evidence): LOW 4/4, MID 4/4,
HIGH 4/4, 6 APPLICABLE / 6 NEUTRAL balance preserved.
