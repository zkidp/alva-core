# Trajectory Decomposition Specification

Each of the 12 L4 trajectories is replayed from its exact frozen baseline at provider-request resolution. Accepted `edit_exact` calls are applied in original order with their original arguments; a mismatch in the exact old text fails validation. Each request row records tool effects, inspected files and top-level declarations, accepted/rejected mutations, revision, provider usage, mechanical obligations, compiler result when invoked, and an independently rerun public verifier result.

Mechanical state uses the frozen NEXT-04 oracle: Python parsing must succeed, every reference top-level function must have the reference positional arity, and every modeled `render`, `public_render`, `run_all`, or `step_*` call must have the reference arity. `MECHANICAL_CLOSURE_REQUEST` is the earliest request after which this predicate is true for the stable suffix.

`SEMANTIC_VALUE_CLOSURE_REQUEST` is the earliest request after which the public verifier is PASS for the stable suffix. Hidden acceptance does not participate.

Observable request classes are assigned in this precedence order:

1. `RECOVERY`: stale response or rejected edit.
2. `MIXED_OR_UNCLASSIFIABLE`: accepted edit changes both modeled mechanical relations and the AST remaining after function/call argument shapes are removed.
3. `MECHANICAL_PROPAGATION`: accepted edit changes modeled signature/call obligations only.
4. `SEMANTIC_VALUE_RESOLUTION`: accepted edit changes the non-mechanical AST only.
5. `VERIFICATION`: check or public test.
6. `DISCOVERY`: all remaining requests.

This is an observable-effects classification, not an inference about model psychology. “Requests used before closure” counts the closure-producing request. “Requests remaining” excludes it. Token splits use frozen provider usage and include cached input in the provider total.

