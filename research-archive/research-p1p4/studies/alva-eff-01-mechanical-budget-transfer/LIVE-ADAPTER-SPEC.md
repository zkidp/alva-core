# Live Adapter Specification

`LIVE_CHANGE_SIGNATURE_ADAPTER_V1` accepts an exact base revision, target entity, new parameter name, and one of `str`, `int`, or `bool`. It parses only current top-level Python source, resolves imports and alias re-exports, constructs the transitive reverse caller set, and stages deterministic additions to affected function signatures and modeled call arguments.

The adapter changes neither the target function body nor unrelated source. It validates staged syntax and propagated signatures before publication. Publication uses a complete staged copy plus rollback bytes; injected publication failure is qualified to leave the canonical revision unchanged. A stale base fails closed.

The operation does not read task, reference, hidden, verifier, regression, seed, outcome, or other-arm paths. It does not invent the target semantic expression. In this generated family, the public parameter provides a unique mechanically justified forwarding value throughout the transitive caller chain, so conformance creates zero typed holes. Semantic implementation of `core.render` remains ordinary agent work.

