# No-model rehearsal results (2026-08-27)

Runner: `alva-core/tests/e3/runner/` @ `17b1636`
(rehearsal_runner.py + runner_core.py + formal_runner.py).

Updated 2026-08-27 (execution closure): runner now @ `344ed06` with the
full formal execution path (relay loop, separate probe session, arm-blind
verifier, raw artifacts, reachable revisions, crash wrapper, content leak
scan).

## Result

```text
96/96 slots OK
24 tasks x 2 arms x 2 reps
```

Routes exercised exactly as pre-registered:

```text
MATCHED LOW : frozen LOW canonical sequence                -> verifier PASS
MATCHED HIGH: migrate_signature -> check -> commit          -> verifier PASS
NEUTRAL LOW : frozen LOW canonical sequence                -> verifier PASS
NEUTRAL HIGH: SAME canonical sequence with E3 gate ON       -> verifier PASS
```

Per-slot gates (all PASS on every slot):

- workspace leak gate (fixture allowlist only)
- tool-surface gate (LOW: migrate_signature inert/unknown-tool;
  HIGH: dispatched to entity resolution)
- arm-blind hidden verifier (workspace + host checkspec only; arm never
  passed)
- call-log schema (ordinal, tool, args, ok, result, output_revision,
  timestamps, session id) consumable by the frozen churn classifier
- provenance record complete (task/group/arm/rep, source commit, binary
  SHA, fixture hash, workspace pre-run hash, gate env, model fields,
  runner commit, timestamps, termination)

## Defect found and fixed during rehearsal

Zero-caller matched task (M04) exposed an op defect: `migrate_signature`
parsed the literal value even when no callers exist, rejecting the empty
value. Fixed in `alva/src/main.rs` (value parsed only when callers exist);
golden-pair suite re-run PASS; rehearsal 96/96 after the fix.

## Formal-mode fail-closed checks

```text
no E3_EXECUTION_AUTHORIZED            -> FAIL_CLOSED (exit 1)
authorized but no model relay config  -> HOLD_MODEL_NOT_CONFIGURED (exit 2,
                                        provenance recorded)
run manifest containing solution text -> FAIL_CLOSED
```

## Formal-path no-model rehearsal (execution closure)

`formal_runner.py --relay scripted` with deterministic host scripts on
M04/N04 x LOW/HIGH: all 4 slots terminate OK with complete artifacts:

```text
RUN-<id>-<arm>-r1/
  provenance.json       (task/group/arm/rep, binary+fixture+workspace
                         hashes, gate env, model, runner, timestamps,
                         termination)
  trajectory.jsonl      (raw per-call facts; entity/revision separated)
  verifier.json         (arm-blind hidden verifier result)
  final-state.json      (module heads + semantic hash + reachable set)
  churn-derived.json    (frozen classifier output from the raw log)
```

Verified: surface probe runs in a separate discarded session (the
experimental trajectory contains only begin -> task ops -> check -> commit);
gate env recorded per arm; reachable revision sets present; verifier PASS.

## Remaining before formal runs

1. Pin the model relay protocol + provider/version (final readiness).
2. Final preregistration hash freeze (FINAL-PREREGISTRATION-FREEZE.md).
3. Formal model runs (NOT authorized yet).
