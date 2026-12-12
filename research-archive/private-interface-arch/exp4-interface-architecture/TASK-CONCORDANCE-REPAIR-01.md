# TASK-CONCORDANCE-REPAIR-01 — corrected follow-up for defective tasks

> Date: 2026-08-29 · Status: **GO** (authorized)
> Basis: E4 layer 5 (POST-HOC EXPLORATORY) found statement/checkspec/
> fixture inconsistencies in A03/A06/A08/A11.
> This amendment authorizes artifact repair and a **post-hoc corrective
> replication (E4R)**. It does NOT change the original E4 96-run, its
> freeze, or any preregistered gate.

## 1. Repair policy (frozen)

```text
1. The agent-facing task statement is the AUTHORITATIVE specification
   (it is the only input the model receives). Statement bytes are frozen
   in TASK-STATEMENTS.json and are NOT modified.
2. Only fixture / checkspec / canonical reference (and their wrong
   variants) may be repaired, to make them consistent with the statement.
3. Repairs must NOT be selected based on which arm passed/failed.
4. Original artifacts under tasks/authoring/ are retained unchanged;
   repaired copies live under tasks/repaired/.
5. Coordination metadata for repaired tasks is re-derived and recorded
   (no silent changes).
6. Every repaired task must pass TASK-CONCORDANCE-GATE-01 before any
   Luna call (zero-model qualification, same discipline as authoring).
```

## 2. Repaired tasks (summary of the fix)

| task | defect found | repair applied |
|---|---|---|
| A03 | checkspec demanded `save` call count 0; statement says call `inc` instead of `(int 1)` (keep the `save` call) | checkspec: run1 calls `inc`, `save` count stays 1, `inc` body literal 1; reference = `save(inc(1))` |
| A06 | fixture had `run`; statement says rename `save` -> `persist`; checkspec demanded `exec` | fixture: function is `save`; checkspec: `save` absent, `persist` exists, all three callers call `persist`; reference = save->persist rename |
| A08 | fixture already contained `flag=1`; statement says add `flag`; checkspec demanded `retries` with `[1,1]` | fixture: Config has no `flag`; checkspec: `default_config` literal `[1]`, `make_config` literal `[1]`; reference adds `flag=1` in both constructors |
| A11 | statement says two consumers; fixture/checkspec had four; "set it" vs literal 1 | fixture: two consumers (`consume1`,`consume2`); checkspec: constructor literal `[1]`, both consumers read the field; reference adds `timeout=1` and updates both consumers |

Per-task repaired artifacts (fixture, checkspec, metadata, canonical TEXT
reference, wrong variants w1/w2) are in `tasks/repaired/`.

## 3. TASK-CONCORDANCE-GATE-01 (new authoring gate)

For every task (including future authoring), all of the following must hold
before any model run:

```text
G1  statement bytes are identical to the frozen TASK-STATEMENTS.json entry
G2  every entity/operation named in the statement exists in the fixture or
    is exactly the delta the checkspec requires (no third-party targets)
G3  the checkspec requires exactly the statement's delta and nothing more
    (no extra fields/entities/values/consumers not mentioned)
G4  canonical reference passes the hidden verifier (reference PASS)
G5  every wrong variant fails the hidden verifier (wrong variants FAIL)
G6  fixture compiles under the pinned binary (baseline check PASS)
G7  coordination metadata is exact integers re-derived from the fixture
```

## 4. E4R design (post-hoc corrective replication)

```text
scope        : 4 repaired tasks x 4 arms x 2 reps = 32 new Luna runs
model        : gpt-5.6-luna (same as E4)
binary       : eeb8d437... (same pinned binary)
arm schemas  : same four frozen TOOLS-*.json
tool cap     : max_tool_steps = 32 (same)
verifier     : same arm-blind hidden-verifier family
runner       : formal_luna_runner.py (generalized for N tasks)
output       : separate run directory (NOT merged into formal/run-01)
label        : post-hoc corrective replication / repaired-task follow-up
```

## 5. Data views after E4R

```text
Original E4   : the 96 observations as frozen (54/42), never rewritten,
                never re-scored, never silently merged.
Corrected view : 8 non-defective tasks (64 runs) + E4R 4 repaired tasks
                (32 runs) = 96-run composite, explicitly labeled
                post-hoc corrected dataset, NOT the preregistered
                tournament. Used only for architecture shortlisting
                support.
```

## 6. Not changed / not authorized

```text
original 96-run freeze        : unchanged (archive e9ab8f4d...)
preregistered gates/metrics   : unchanged
statement text                : unchanged
compiler / core capability    : unchanged
FINAL-STATE-REPLAY-CROSSCHECK : deferred (after E4R)
Final Results/Discussion      : deferred (after E4R)
```
