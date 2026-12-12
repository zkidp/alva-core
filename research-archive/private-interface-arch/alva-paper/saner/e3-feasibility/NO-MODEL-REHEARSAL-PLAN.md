# No-model rehearsal plan (E3 formal runs)

Purpose: prove the formal runner wiring end-to-end WITHOUT any model call,
for every task x arm x rep slot, before the first formal model run.

## What the formal runner must do (per run)

```text
1. copy fixture/ ONLY into a fresh isolated workspace
2. inject the task statement (host side; not written into the workspace)
3. set the arm: LOW (E3 gate OFF) or HIGH (E3 gate ON)
4. start the agent relay with per-call recording
   (tool, args, ok, result, output_revision, timestamp)
5. run the container with the 8-assertion isolation gate
6. on exit, run the host hidden verifier against the committed store
7. append the run record (task, arm, rep, call log, verifier outcome,
   provenance digests) to the frozen analysis inputs
```

## Rehearsal scope

```text
24 tasks x 2 arms x 2 reps = 96 slots
```

Each slot is dry-run with a deterministic stub instead of a model:

- MATCHED + LOW: replay the frozen LOW canonical sequence;
- MATCHED + HIGH: call `migrate_signature` (frozen inputs) -> check ->
  commit;
- NEUTRAL + LOW: replay the frozen LOW canonical sequence;
- NEUTRAL + HIGH: replay the SAME frozen LOW canonical sequence with the
  E3 gate ON (the HIGH arm for neutral tasks is "same ordinary tools plus
  an extra, irrelevant exposed operation", NOT a forced call to
  `migrate_signature`);

This verifies that gate ON does not disturb the ordinary tool path and
that the formal HIGH environment differs from LOW only by the extra
exposed operation.

Additional per-slot assertions (rehearsal):

- assert: runner records per-call logs the frozen churn classifier can
  consume; hidden verifier runs arm-blind and passes on the reference
  sequence; workspace leak gate PASS; tool-surface gate PASS (LOW 41 /
  HIGH 42); call-log schema PASS; provenance complete; isolation/reset
  PASS.

## Pass criteria

```text
- 96/96 slots complete (24 tasks x 2 arms x 2 reps) with valid run records
  and the exact route per group/arm above
- churn classifier produces a score for every reference sequence
- hidden verifier PASS on every reference sequence, invoked arm-blind
  (verifier receives only workspace + host-side checkspec, never the arm)
- tool-surface gate PASS on every slot (LOW: migrate_signature NOT
  visible/inert; HIGH: visible)
- workspace leak gate PASS on every slot
- isolation/reset gate passes on every slot
- no network except the model relay host (relay unreachable in rehearsal)
- no candidate.json / checkspec / verifier / reference files inside any
  agent-visible workspace (see METADATA-LEAKAGE-AUDIT.md)
```

## Not in scope

- Any model call.
- Outcome-based decisions.
