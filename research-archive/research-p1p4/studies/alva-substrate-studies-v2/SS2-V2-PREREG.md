# SS2-V2 Semantic Guidance Preregistration Draft

Status: `DESIGN_ONLY_DRAFT / MODEL_EXECUTION_NOT_AUTHORIZED`.

SS2-V2 retains PLAIN (P), STRUCTURED-EQUIVALENT (S) and REPAIR-CLOSURE (R).
P and S contain identical normalized diagnostic atoms in different
representations. R adds only compiler-derived coordination information. All
arms use the same common substrate, transactional text mutation, model, task,
verifier, budget and termination.

The formal population is 96 generated tasks, 12 per stratum, with three
sessions per arm: `96 × 3 × 3 = 864`. Sixteen pilot tasks receive two sessions
per arm: 96 pilot sessions.

For task t, S(a,t) is verifier PASS count/3. The task-paired primary is:

```text
d_R(t) = S(R,t) - S(S,t)
H0: mean d_R <= 0.05
H1: mean d_R >  0.05
```

Use a one-sided paired task-level test at alpha 0.05; PASS requires the 95%
lower confidence bound above 0.05 and no safety failure. P-versus-S remains a
secondary representation/equivalence assessment.

The hidden transformation specification feeds a Construction Builder and a
separately implemented Independent Oracle Builder. The latter recomputes
graph-motif truth and Mechanical Impact Oracle M from compiler/AIR state; it
cannot import construction code or read the canonical reference tree. The live
Repair Closure generator C cannot read the
manifest, M, reference, correctness oracle, verifier, outcomes, arm or seed.
Every admitted candidate requires nonempty M, recall 1.0, precision at least
0.75, at most two false positives, valid compiler evidence and zero forbidden
access.

Existing SS2 G1 and common-path G2 evidence are carried forward subject to the
common exact-binary gate. Per-candidate fidelity is rerun on the V2 generated
population before membership. No current SS2 candidate is a V2 observation.

Reference, targeted wrong variants, random malformed states and unrelated valid
edits must pass the common zero-model oracle mutation qualification.
