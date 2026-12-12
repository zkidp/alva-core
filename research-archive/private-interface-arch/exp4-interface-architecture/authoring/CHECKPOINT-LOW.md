# Checkpoint LOW: A01-A04 authoring + zero-model qualification

Status: **A01-A04 ALL PASS (qualification + convergence) after
CANONICALIZATION-FIX-01 (shared canonical function-node constructor);
re-run on the new Experiment A binary (eeb8d437...). No model calls.**
The original A03 convergence HOLD was resolved by the fix, not by weakening
the gate or substituting the task (see CANONICALIZATION-FIX-01.md).

## A02 redefinition (rename_entity capability result)

The requested mechanical test showed **`rename_entity` does NOT naturally
support parameter entities**:

- `rename_entity entity=m10.save.param.x new_name=val` -> `entity not
  found` (resolve_entity_in_graph resolves revisions, modules, and
  `module.fn` functions only; no parameter addressing).
- `rename_symbol` (the underlying renamer) only rewrites `ref`/`call`
  nodes by bare symbol name, globally, and the parameter declaration's
  name field is not covered, so a rename leaves the declaration stale.
- Parameter revision is not exposed by `inspect_function`, so a
  `change_field`-based workaround is not reliably addressable either.

Per the review rule, A02 was therefore **not forced into APPLICABLE**;
the LOW-batch A02 was redefined to **effect declaration change
(pure -> io on one function, `set_effect`-APPLICABLE)**, restoring the 6th
AFFORDANCE-APPLICABLE task (A02', A05, A06, A07, A09, A10). Parameter
rename remains a documented capability gap in the current operation set.

## Per-task results

| Task | Affordance | Qual: unmodified FAIL | Qual: TEXT PASS | Qual: FULL PASS | Wrong variants FAIL | Convergence S_text==S_full | Check parity |
|---|---|---|---|---|---|---|---|
| A01 literal change | NEUTRAL | PASS | PASS | PASS | 2/2 | **PASS** | PASS |
| A02 effect change | APPLICABLE (set_effect) | PASS | PASS | PASS | 2/2 | **PASS** | PASS |
| A03 helper + call site | NEUTRAL | PASS | PASS | PASS | 2/2 | **PASS (after fix)** | PASS |
| A04 x+x return | NEUTRAL | PASS | PASS | PASS | 2/2 | **PASS** | PASS |

Exact hashes and coordination metadata are in
`QUALIFICATION-RECORD.json` / `CONVERGENCE-RECORD.json` (fixture tree SHA,
`src/main.alva` SHA, baseline semantic hash, `fan_out`/`affected_modules`/
`dependent_sites` as exact integers).

## A03 convergence - resolved (was HOLD)

The original HOLD was a genuine pre-run architectural finding: the AEP
`add_function` path materialized function nodes without the `eff` field
that the text parser emits, so content-addressed revisions (and the
whole-graph semantic hash) differed for the same logical function.
CANONICALIZATION-FIX-01 introduced a shared canonical function-node
constructor used by both paths; with the new binary the whole-graph hash
equality holds for A03 (and all four tasks). The fix is general
(parser + AEP share one constructor), with CANO-01/02/03 regression tests,
and did not weaken the gate or change any task/verifier/semantics.

## Artifacts

```text
tasks/authoring/
  A01/  A02/  A03/  A04/
    fixture/src/main.alva + alva.toml
    checkspec.json
    metadata.json            (exact coordination values)
    solutions/text/main.alva (canonical TEXT)
    wrong/w1/main.alva       (canonical FULL is implemented in
    wrong/w2/main.alva        run_checkpoint_low.py, deterministic ops)
  QUALIFICATION-RECORD.json
  CONVERGENCE-RECORD.json
scaffold_a01_a04.py          (reproduces all authored files)
run_checkpoint_low.py        (server-side zero-model driver)
```

Zero model calls were made. All verification ran with the frozen Linux
binary (`512e4e13...`) and the frozen `hidden_verifier.py`.
