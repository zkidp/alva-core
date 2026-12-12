# Held-out task-family specification

Exact tasks and acceptance contracts are private and hash-bound before any
model execution. The public family design is:

| Family | Frozen IDs | Maintenance demand | Required black-box dimensions |
|---|---|---|---|
| Cross-module API/signature evolution | P3-API-01, P3-API-02 | Evolve a public callable and all affected consumers without weakening existing behavior | new invocation, old-edge rejection/compatibility as specified, direct and transitive callers, negative inputs, regressions |
| Persisted state/schema evolution | P3-STATE-01, P3-STATE-02 | Change persisted representation while preserving restart and migration behavior | fresh state, old state, restart, idempotence, malformed state, crash boundary, regressions |
| Config/behavior propagation | P3-CONFIG-01, P3-CONFIG-02 | Carry a configuration decision through loading, orchestration, and externally visible behavior | default, explicit override, invalid config, multiple consumers, restart where applicable, regressions |

P3-API-02, P3-STATE-02, and P3-CONFIG-02 contain predeclared stale/concurrent
perturbations. The perturbation schedule, exact alternate source revision, task
text, and all expected outputs are held only in the private task package. They
are not selected or changed after observing model behavior.

Every task acceptance must fail on its exact baseline for the intended missing
behavior, pass a separately qualified reference state, reject at least one
plausible partial implementation, and preserve a common regression suite.
