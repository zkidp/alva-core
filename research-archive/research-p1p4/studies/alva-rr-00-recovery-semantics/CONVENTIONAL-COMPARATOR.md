# Conventional Comparator

The comparator is intentionally strong: ordinary Git state, semantic merge verification, and the current Paper 1 Authority trace semantics are each credited for what they actually provide.

| Capability | Git / normal three-way | SafeMerge-style semantic verification | Current Authority trace | Candidate contract |
|---|---:|---:|---:|---:|
| Detect stale base | Indirectly through changed base/conflict/rebase state | Requires supplied versions | Yes | Yes |
| Produce state change | Yes | Verifies a candidate; merge producer is separate | Yes | Prototype can apply supported operations |
| Detect already-satisfied explicit intent | Patch-equivalence/empty cases only, not general operation semantics | May prove variant preservation when specifications apply | Not as a distinct recorded outcome | Yes, for request-derived witnesses |
| Distinguish no-op unresolved recovery | Conflict/empty state does not encode the requested predicate | Can detect semantic conflict for supported programs, but not this API outcome by default | No: procedure success can coexist with absent intent | Yes |
| Verify explicit operation intent | No general mechanism | Strong semantic overlap using base/variants and verification relation | Final hidden intention predicates exist only for evaluation | Yes, narrowly, from public request fields |
| Require hidden oracle | No | No hidden oracle, but requires analyzable programs/specification relation | Runtime success does not; Paper 1 final I1/I2 evaluation does | No |
| Agent-visible status granularity | conflict/continue/abort/empty plus textual diagnostics | verification success/failure | coarse operation success plus separate telemetry | five outcomes plus witness/revision fields |

## Interpretation

The candidate does not replace Git or semantic merge. It contributes only when an authorized operation already has a narrow public witness. SafeMerge is a meaningful conceptual predecessor: it demonstrates that syntactic integration success is weaker than semantic preservation. The candidate moves that principle to the result contract of an agent-facing recovery operation and explicitly represents unresolved completion.
