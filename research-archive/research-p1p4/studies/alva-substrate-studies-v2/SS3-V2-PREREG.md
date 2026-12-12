# SS3-V2 Transactional Authority Preregistration Draft

Status: `DESIGN_ONLY_DRAFT / MODEL_EXECUTION_NOT_AUTHORIZED`.

SS3-V2 compares ordinary source plus Git coordination (G) with the ALVA
authoritative transactional substrate (A). Both arms permit text editing and
hold model, task, compiler, verifier, communication and recovery cap fixed.
The intervention is authority: revision validation, stale rejection,
transaction lifecycle, atomic commit, reconciliation and locking.

The formal population is 72 generated conflict-enriched tasks, nine per
stratum. Each task uses three frozen interleavings, two arms and two independent
agent sessions per interleaving: `72 × 3 × 2 × 2 = 864`. Eight pilot tasks use
the same cells: 96 pilot sessions.

Each session-level safe-integration outcome is binary. For task t, arm a and
interleaving j, the interleaving score is the arithmetic mean of its two fresh
session outcomes. `S(t,a)` is the arithmetic mean of the three interleaving
scores, equivalently the mean of all six session outcomes with equal weight.
Its support is `{0, 1/6, 2/6, ..., 1}`. A session passes only when I1 and I2,
compiler, structural oracle and behavioral verifier all pass, with no silent
lost update, invalid integration, partial commit, accepted stale write or
manual arbitration.

```text
d(t) = S(t,A) - S(t,G)
H0: mean d <= 0.10
H1: mean d >  0.10
```

Use a one-sided paired task-level test at alpha 0.05. PASS requires p<0.05,
observed mean above 0.10 and no fail-closed substrate incident. The no-conflict
false-positive sentinel remains a one-sided 95% lower-bound test against 0.05.

Ground truth is mechanical: P0, T1, T2, I1 and I2 derive through independent
construction and oracle implementation paths. T* is canonical reference
evidence, not the correctness oracle; the verifier cannot read its tree.
Auditors do not vote on conflict truth. The existing
M1-M12 result remains historical behavioral qualification, but must replay on
the final common binary before V2 task generation is authorized.
