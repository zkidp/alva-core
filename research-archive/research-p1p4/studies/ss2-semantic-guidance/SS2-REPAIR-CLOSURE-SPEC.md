# SS2 Repair-Closure Specification

Arm R receives the Arm-S canonical diagnostic plus a compiler-generated,
read-only closure object containing:

- root cause;
- affected entities and sites;
- obligations required at each site;
- a deterministic dependency order;
- estimated propagation scope.

Every item must carry compiler evidence and a stable entity/location identity.
The closure cannot contain a completed patch, literal replacement text, hidden
reference answer, verifier result, or arm-specific task hint. It never mutates
the program. The agent chooses and performs all edits through the same
transactional text path used by P and S.

Completeness and false-positive behavior are governed by
`SS2-TREATMENT-FIDELITY-ADMISSION.md`. Its Mechanical Impact Oracle is separate
from the Task Correctness Oracle. The generator cannot read either oracle,
reference/gold/verifier material, hidden task structure, outcomes, or seed.
