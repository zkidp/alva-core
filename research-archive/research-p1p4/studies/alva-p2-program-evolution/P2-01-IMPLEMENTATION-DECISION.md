# P2-01 Implementation Decision

## B. IMPLEMENT_EXTERNAL_LEDGER_FIRST

The qualified chains require stable obligation IDs, explicit retirement, verifier identity and revision-bound evidence, but the capability audit shows that all of these can be represented by a source-authoritative external ledger for this bounded workload. Implementing a language kernel now would assume the thesis instead of testing it.

P2-02, if separately authorized, should first implement the S1 ledger and exercise both source and AIR projections against the same lifecycle semantics. A later A mechanism is justified only if a concrete capability or measurable outcome cannot be matched without authoritative semantic state.

This decision does not delete or redesign AIR, RecoveryContext, Minimal Iterative Recovery or Post-Response Action Drain. It authorizes no model experiment and no core change.
