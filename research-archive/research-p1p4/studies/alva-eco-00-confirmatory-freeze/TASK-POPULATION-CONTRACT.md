# ECO-01 task-population contract

Generator family:

- Base V2 SHA256: `2c0f3fe7017d0063625ae55f62aa76c85e633896fec7077fffd2477fc38b53a8`.
- Low-profile SHA256: `e9c52b9c99fb24aa6e4586018c8cb2616ae19387d507f1d0f11f593493b97113`.

No difficulty selection is permitted. The population is balanced equally over 24 cells:

- profiles: `L1`, `L2`, `L3`, `L4`;
- archetypes: `STAR_FANOUT`, `LAYERED_PROPAGATION`, `BRANCHED_DAG`, `DIAMOND_PROPAGATION`, `MULTI_MODULE_FANOUT`, `ALIAS_REEXPORT_PATH`.

At final `N=1824`, allocate exactly 76 tasks to every profile-by-archetype cell. Every task runs both arms.

Seed and schedule algorithm, frozen before generation:

1. Enumerate cells lexicographically in the orders above and within-cell index `0..75`.
2. Derive a 256-bit candidate seed as SHA256 of UTF-8 `ALVA-ECO-01|TASK|<profile>|<archetype>|<index>`.
3. Reject the entire freeze on any seed collision, generator failure, qualification failure, or EFF-01 seed reuse; do not replace individual tasks.
4. Qualify all tasks with the existing zero-model source/reference/public/hidden/regression freshness and operator-coverage checks.
5. For each model independently, derive arm-order key SHA256 of `ALVA-ECO-01|<model>|ORDER|<task-id>` and sort tasks by that key; alternate the first arm within every 24-task block while maintaining complete paired execution.
6. Freeze the full tasks, hashes, schedule, and arm ordering in a future execution-freeze commit before any provider call.

This node does not generate tasks or schedules. The algorithm is frozen; execution remains blocked by the ECO-00 cost disposition.

## Raw-first evidence contract

Before aggregation, preserve privately for every request and action: exact request bytes/hash, input-count request/result, complete response bytes/hash and provider identity/usage, ordered function calls, tool results, admission decisions, revisions, intermediate/final source trees, qualification and terminal host verification. Public Git receives immutable manifests/hashes and derived results, not private response contents or secrets. Missing usage is unknown, never zero. Completed-response action drain, duplicate-call prevention, safety/authority gates, and no automatic retry remain frozen.
