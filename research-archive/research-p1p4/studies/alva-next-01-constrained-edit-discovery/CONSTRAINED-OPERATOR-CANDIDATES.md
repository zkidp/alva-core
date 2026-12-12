# Constrained operator candidates

Six families were examined. Three were selected for zero-model prototypes:

1. `RENAME_ENTITY_SAFE`: high deterministic coverage; every known reference
   edge and import can be rewritten without a semantic choice.
2. `CHANGE_SIGNATURE`: declarations and arity can be propagated; new argument
   values become typed holes when no existing binding proves the value.
3. `ENUM_VARIANT_EVOLVE`: the declaration is extended and affected matches
   receive typed branch holes rather than invented behavior.

`RETURN_TYPE_EVOLVE`, `EFFECT_CAPABILITY_EVOLVE`, and
`MODULE_INTERFACE_EVOLVE` remain candidates, but are not separately
prototyped here because their useful mechanics overlap the selected primitives
and their semantic conversion/default policies require additional contracts.

None of these operators is a warning, map, checklist, or ledger: each changes
the set of graph states the caller can directly produce.

