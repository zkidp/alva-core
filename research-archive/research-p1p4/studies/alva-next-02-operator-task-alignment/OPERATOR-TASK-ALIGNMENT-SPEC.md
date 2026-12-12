# Operator/task alignment

- `RENAME_ENTITY_SAFE`: stable-identity rename across true references,
  aliases, re-exports, scopes and homonyms. Reflection and stringly references
  are excluded.
- `CHANGE_SIGNATURE`: public signature and mechanically known caller/arity
  propagation. Caller-specific argument values remain semantic typed holes.
- `ENUM_VARIANT_EVOLVE`: variant declaration and mechanically known exhaustive
  consumer sites. Branch behavior remains a typed semantic hole.

Difficulty changes only structural fan-out and identity/propagation burden.
Ordinary source tools, diagnostics, public tests, budget and prompt clarity are
constant. No lane removes normal coding affordances.

