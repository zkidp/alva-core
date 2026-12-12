# Fresh Development Population

RR-01 is designed for 24 fresh tasks: three operation families × four predeclared recovery-state classes × two structural variants. Each task has one A0 and one A1 session, for 48 sessions total.

| Class | Underlying transition | Expected A1 |
|---|---|---|
| A | no state change; authorized intent absent | `RECOVERY_UNRESOLVED` |
| B | no state change; concurrent writer already satisfied intent | `RECOVERY_ALREADY_SATISFIED` |
| C | state changes in an unrelated way; authorized intent remains absent | `RECOVERY_UNRESOLVED` |
| D | state changes and authorized intent holds | `RECOVERY_APPLIED` |

Variant 01 uses a commuting update on a different entity. Variant 02 creates a stale exact-text conflict in the same declaration for signature/effect cases and the same module for rename cases, while keeping the two public intentions jointly satisfiable. The deterministic perturbation occurs after the agent's base is fixed and before recovery.

An irreconcilable semantic-conflict sentinel is qualified as `RECOVERY_REJECTED` but excluded from the 24 utility tasks because no final state can satisfy contradictory public intentions. This preserves the joint-correctness reachability gate instead of disguising an impossible task as model failure. A non-machine-checkable natural-language sentinel is likewise excluded.

Admission is determined entirely from the frozen public operation, current state, compiler result, and public source verifier. No future model behavior, Paper 1 task, hidden outcome, or reference patch selects membership.

Exact states, public assignments, source hashes, compiler checks, perturbations, and reachability rows are in `REACHABILITY-QUALIFICATION.json`.
