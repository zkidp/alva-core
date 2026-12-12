# P3-03 — Transparent Transactional Substrate

P3-03 asks whether ALVA-derived stale rejection, atomic publication, and checked-change semantics can provide agent utility while transaction lifecycle management is completely hidden behind a conventional Python source-edit interface. Python source remains authoritative.

This is a distinct hypothesis motivated by P3-02. It is not a rescue, continuation, reinterpretation, or replacement of P3-01. P3-01 remains `CLOSED_COMPLETE / TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY`; P3-02 remains `DESIGN_TRANSPARENT_SUBSTRATE_AS_DISTINCT_NEW_HYPOTHESIS`.

## Frozen boundaries

S0 and S1 expose byte-identical prompts and tools. Both return the same ordinary post-edit Python check after every accepted exact edit. The model is not told its arm. S1 alone implements private staging, exact-patch replay, CAS, and atomic publication inside the host.

No Python AIR, semantic navigation, AST mutation, obligation ledger, RecoveryContext, task hint, hidden-evaluator-derived hint, or ALVA grammar change is included. G0 executes no model pilot.
