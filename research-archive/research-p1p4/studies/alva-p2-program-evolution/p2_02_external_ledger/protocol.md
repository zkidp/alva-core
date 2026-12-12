# P2-02 Protocol

## Intended prospective order

For each frozen transition: verify exact source predecessor; load active ledger state; apply only frozen authority events; index current source; classify evidence; consume the frozen reference state; map source entities with deterministic ambiguity failure; invalidate by declared dependency fingerprints; run independent verifiers; append evidence; advance linear source authority.

## Authority and governance

Source files declared by the manifest remain the sole program authority. Ledger events are hash-chained metadata. Authority and verifier write capabilities are separated. The agent-facing query exposes no mutation method, reference answer, future step, hidden evaluator case, AIR identity or repair plan.

## Fail-closed preflight

Task text, obligation statements, reference state and evaluator rules must agree before transition processing. A mismatch stops the run and makes all precision/capability metrics not computable. That gate triggered on BUILD-E02/E03 in the required parent.
