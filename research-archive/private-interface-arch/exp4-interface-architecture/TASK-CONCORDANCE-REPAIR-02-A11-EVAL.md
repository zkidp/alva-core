# TASK-CONCORDANCE-REPAIR-02 / A11-EVAL-REPAIR-01

> Date: 2026-08-29 · Status: **FROZEN (evaluation-semantics repair)**
> Applies to: task A11 only (repaired artifact set). No model rerun.
> Designation: **post-hoc concordance-corrected sensitivity analysis**.

## 1. Verdicts (frozen)

```text
A11 literal-1 predicate        : REJECT (unsupported by the statement)
A11 statement amendment        : REJECT (statement is authoritative; frozen)
A11 checkspec concordance repair : GO (this record)
A11 model rerun                : NOT AUTHORIZED
Frozen trajectory replay +
  corrected-verifier sensitivity : GO
Original E4 / E4R freezes      : UNCHANGED
```

Rationale: the E4R post-hoc coding (`4e7abb8`) showed 6/6 text-family A11
cells adopted the same reasonable implementation (new `timeout` parameter,
constructor initializes `(timeout (ref timeout))`, both consumers read the
field) and failed only because the checkspec required `literal 1` — a value
the authoritative statement never specifies. Repairing the evaluation to
the statement, not the model, is the methodologically clean direction.

## 2. A11 authoritative requirements (corrected evaluation semantics)

```text
1. Request has timeout : i64
2. the constructor (core.new_request) initializes the timeout field
3. the required consumers (svc.consume1, svc.consume2) read/use timeout
4. project/checker remains valid
5. no unrelated semantic changes

NOT required:
- timeout must equal literal 1
- the constructor must use a particular implementation strategy
  (literal 1, parameter ref, or any other well-typed i64 expression are
  all acceptable)
```

## 3. Sensitivity evaluation (frozen method)

```text
inputs      : frozen E4R trajectories (archive 3f9bc340...) for A11 x8
replay      : final text state per cell reconstructed from the LAST
              full write_file per source file (all 6 text-family cells
              end with full writes; FULL cells have no committed state)
check 1     : alva project check (validity) must pass
check 2     : core.alva Request record contains (field timeout (prim i64))
check 3     : core.alva new_request initializes a timeout field
check 4     : svc.alva consume1/consume2 read field "timeout" and
              contain no (call len ...)
check 5     : no unrelated file/function changes (trajectory writes only
              core.alva and svc.alva)
```

Sanity runs before scoring: repaired canonical A11 solution must PASS;
repaired wrong variants w1/w2 must FAIL under the corrected semantics.

## 4. Reporting rules

```text
E4R raw                          : 15/32 (permanent, unchanged)
A11 concordance-corrected view   : replay-derived result, reported
                                   separately, labeled post-hoc
                                   sensitivity, NOT confirmatory
Corrected composite (sensitivity): 8 non-defective tasks (64) + E4R
                                   non-A11 (24) + A11 corrected (8)
                                   = 96, explicitly sensitivity view
```

## 5. Not changed

```text
statement text                  : unchanged
E4/E4R freezes                  : unchanged
frozen E3 hidden verifier       : unchanged (sensitivity checks are
                                  analysis-layer, text + project-check)
compiler / core capability      : unchanged
```
