# Bounded Recovery Reachability

Operational definition: given current state `S`, explicit displaced intent `I`, public recovery actions `A`, and preserved current-state predicates `P`, reachability exists when an allowed sequence of at most the declared bound produces `S'` such that `I(S')` and every predicate in `P` hold.

This is a bounded interface property, not a general decidability claim.

| Fixture | Result | Reason |
|---|---|---|
| stale rename, old name still present | `REACHABLE` | Public `RENAME_ENTITY` creates the request-derived witness in one step. |
| stale signature change plus unrelated concurrent entity | `REACHABLE` | Public `CHANGE_SIGNATURE` preserves the concurrent entity and establishes the signature witness. |
| commuting effect edit | `REACHABLE` | The operation touches a distinct explicit entity and preserves the concurrent witness. |
| destination-name collision | `UNREACHABLE_UNDER_INTERFACE` | The only bounded rename action is legally rejected; no public disambiguation action is available. |
| only unrelated metadata action available | `UNREACHABLE_UNDER_INTERFACE` | State can change without satisfying the displaced rename witness. |
| natural-language behavior intent | `UNKNOWN` | No public request-derived machine witness exists. |

The prototype enumerates public action sequences up to two actions and checks both goal and preserved predicates. It does not use reference solutions to search or rank actions.
