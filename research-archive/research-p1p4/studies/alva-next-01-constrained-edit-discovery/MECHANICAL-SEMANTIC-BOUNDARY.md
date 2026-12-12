# Mechanical / semantic boundary

The prototypes may update only facts entailed by the current semantic graph
and the declared structural change. Entity identity, reference edges, imports,
arity, and exhaustiveness sites are mechanical. Business values, conversions,
new branch behavior, and policy defaults are underdetermined.

Every underdetermined position is represented by a typed unresolved hole. A
hole is an explicit non-final state: it is independently countable, causes
closure validation to fail, and cannot be silently replaced with a guessed
literal. Stale base revisions reject the whole transaction. Failed validation
rolls back the whole candidate state.

