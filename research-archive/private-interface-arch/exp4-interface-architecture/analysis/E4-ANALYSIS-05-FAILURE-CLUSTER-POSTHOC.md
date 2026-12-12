# E4 layer 5 (POST-HOC EXPLORATORY) — A03/A06/A08/A11 systematic failure cluster

> Status: **POST-HOC EXPLORATORY** — not pre-registered; not used for
> shortlisting decisions; verifier PASS/FAIL ground truth is unchanged.
> Freeze basis: `formal-raw-freeze/` (archive `e9ab8f4d...`), canonical
> solutions and checkspecs in `tasks/authoring/`.

## Method

For the 32 verifier-FAIL cells of A03/A06/A08/A11 (4 tasks x 4 arms x 2
reps), the following frozen evidence was read:

- recorded per-cell verifier output and reason;
- full tool-call sequence per cell;
- final text state for representative TEXT-arm cells;
- mutation-operation arguments for representative FULL_ALVA/HYBRID cells;
- authoring checkspec, fixture, and canonical solution per task.

Classification uses the A-F taxonomy (A verifier/task bug · B prompt
comprehension · C systematic ALVA-syntax difficulty · D shared tool-surface
gap · E checker/verifier semantic mismatch · F repeated wrong strategy).

## Result: all four tasks were subsequently found to contain authoring
## (statement/checkspec/fixture) defects — category A

The same verifier message repeats in 8/8 cells per task, and the recorded
edits consistently follow the **task statement**, while the verifier and
canonical solution encode a **different target**. The cluster is therefore
explained by statement/checkspec/fixture inconsistency, not by a shared
model or interface limitation.

### A03 (0/8) — statement vs verifier target

```text
statement: "Add a pure function inc ... and call it instead of `(int 1)`
            at the single call site in run1."
verifier : run1 must have 0 calls to save; run1 must call inc;
           inc body contains literal 1
canonical: run1 = (call inc (int 1))   (save call removed entirely)
model edit: run1 = (call save (call inc (int 1)))  (8/8 literal reading)
```

All 8 cells produced `save(inc(1))` (replace the argument, keep the call),
which is the literal reading of "call it instead of `(int 1)`". The
verifier demands removing the `save` call. Classification: **A** (statement
does not specify the required edit; ambiguous with B).

### A06 (0/8) — statement names nonexistent entities

```text
statement: "Rename `save` to `persist` and update all three call sites."
fixture  : functions are run, apply1..3 (no `save`, no `exec`)
checkspec: a06.run absent; a06.exec exists; callers call exec
canonical: run -> exec (function + 3 call sites)
model edit: run -> persist (FULL/HYBRID via rename_entity; TEXT via text)
```

The statement (`save`/`persist`), fixture (`run`), and checkspec (`exec`)
disagree. Models renamed `run` -> `persist`; the verifier requires `exec`.
Classification: **A** (authoring mismatch).

### A08 (0/8) — the required field already exists; verifier wants another

```text
statement: "Add field `flag` (i64) to record Config and set it to 1 in
            both constructor sites."
fixture  : Config already has field flag; default_config already sets
           flag (int 1); make_config sets flag (ref x)
checkspec: default_config literal values [1,1]; make_config [1]
canonical: add a second field retries; default_config flag=1, retries=1;
           make_config flag=ref x, retries=1
model edit: set flag (int 1) in make_config (TEXT); no second field added
```

The statement's field (`flag`) already exists; the verifier/solution
require a different field (`retries`) with two literals in
`default_config`. Models followed the statement. Classification: **A**.

### A11 (0/8) — two consumers vs four; "set it" vs literal 1

```text
statement: "Add field timeout (i64) ... set it in the constructor and
            read it in the two consumers in module svc."
fixture  : svc has four consumers (consume1..4), all calling len/name
checkspec: new_request literal [1]; all four consumers read field timeout
           (no len call)
canonical: new_request sets timeout (int 1); all four consumers read
           field timeout
model edit: added timeout field + timeout param; new_request sets
            (timeout (ref timeout)); updated only consume1/consume2
```

The statement says "two consumers" but the fixture/checkspec have four, and
"set it" was implemented as a parameter/ref rather than the literal `1`
the checkspec requires. Classification: **A** (with B ambiguity on "set
it").

## Cross-task implication (descriptive, causal wording constrained)

```text
32 / 42 verifier FAILs (76.2%) occurred on four tasks that were
subsequently found to contain authoring/specification defects.

For MODEL_FINAL cells, the trajectories strongly indicate that agents
followed the visible task statement while the verifier evaluated a
different target.

For MAX_TOOL_STEPS cells (A03-FULL_ALVA-r1/r2, A03-HYBRID-r1,
A08-FULL_ALVA-r2, A11-FULL_ALVA-r1/r2), the defect may have contributed to
the failure trajectory, but causal attribution is NOT established (no final
state exists; termination was FINAL_STATE_NOT_READY).

Consequence for interpretation:
- the 0/8 cluster must NOT be attributed to interface architecture or to a
  shared model/tool limitation (as a confirmed explanation);
- arm-level correctness on these four tasks may reflect
  statement/checkspec mismatch rather than interface capability; this is
  the reason a corrected follow-up (TASK-CONCORDANCE-REPAIR-01 / E4R) is
  required before architectural interpretation;
- the remaining 10 FAILs (A02 TEXT/TV 4, A04 HYBRID 1, A07 TEXT/TV 4,
  A10 FULL 1) are outside this cluster and remain unclassified here.
```

## Methodological note (for future experiments)

The zero-model qualification (reference PASS, wrong variants rejected)
validated verifier sensitivity but did not verify
`statement <-> fixture <-> checkspec <-> canonical solution` consistency.
This gap is a likely cause of the cluster and should be added to task
authoring gates.

## Boundaries

- POST-HOC EXPLORATORY: no shortlisting decision is made from this layer.
- Verifier PASS/FAIL ground truth (54/42) is unchanged and remains frozen.
- Classification uses recorded verifier outputs, canonical solutions, and
  representative trajectories; full per-cell state reconstruction is
  deferred to `FINAL-STATE-REPLAY-CROSSCHECK`.
- No protocol change, task change, rerun, or replacement is proposed.
