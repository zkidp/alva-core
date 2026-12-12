# Operation-Intent Witness Specification

Witnesses are generated from the authorized request before recovery and evaluated against the current authoritative program state.

| Operation | Request-derived witness | Supported limitation |
|---|---|---|
| `RENAME_ENTITY(old,new,entity_id)` | `old` is absent and `new` resolves to the same public stable entity identity | Does not prove preservation of behavior or every language-specific reflective reference. |
| `CHANGE_SIGNATURE(entity,entity_id,params,returns)` | Stable named entity has exactly the requested parameter list and return type | Does not invent caller arguments or prove call-site behavior. |
| `SET_EFFECT(entity,entity_id,effect)` | Stable named entity exposes exactly the requested effect | Does not prove higher-level task semantics. |

`SET_METADATA` may be mechanically executable but is deliberately not accepted as a program-intent witness. Natural-language requests such as “make it faster” or “preserve behavior” are `INTENT_NOT_MACHINE_CHECKABLE` unless the authorized operation already includes a public machine-checkable predicate. Hidden task oracles, references, expected future states, and privately inferred requirements are never witness sources.

For a rename already performed by another writer, the same request-derived witness permits `RECOVERY_ALREADY_SATISFIED`. For a no-op with the old name still present, it requires `RECOVERY_UNRESOLVED`.
