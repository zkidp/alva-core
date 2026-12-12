
# P2-03 zero-model qualification plan

Before any provider call, verify arm parity for model, reasoning, source state,
compiler/tests, editor/index tools, host continuation, Post-Response Action
Drain, provider adapter, budgets, limits, public task and final verifier. Verify
that only S1 exposes the frozen read-only ledger queries and neither arm exposes
AIR identity, hidden verifier facts, reference transitions, or arm labels.

Freeze templates, schemas, construction rules, configuration, schedule and the
request sealing procedure. Do not freeze placeholder request bytes: each actual
request is sealed only after its authoritative chain state exists and before its
provider call. Model execution remains not authorized.
