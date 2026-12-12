# P3-01 falsifier

The substrate-transfer hypothesis is weakened or rejected for the frozen pilot
if any of the following occurs:

1. S1 accepts a stale-base write, exposes a partially published source set, or
   commits a state that fails its commit-time ordinary check.
2. S1 cannot preserve and subsequently repair an invalid staged state through
   the same public exact-patch path.
3. S0 and S1 differ in model-visible task facts, source baseline, model, budget,
   acceptance, response delivery, or non-transactional safety gates.
4. A task's baseline failure is infrastructural, its reference state does not
   pass, or a predeclared partial mutant also passes the supposedly strong
   acceptance.
5. The prospective paired pilot shows no repeatable task-correctness or safety
   benefit and S1 adds material interaction/cost burden. A null or negative
   result is retained; mechanisms are not expanded to rescue it.

Any common host defect produces a HOLD and an additive repair. Ordinary model
failure, malformed tool arguments, budget exhaustion, and task failure remain
outcomes and are not retried.
