# P2-02 Strong External Obligation Ledger

This directory contains a provider-independent S1 ledger prototype: deterministic source revisions, conventional source indexing, dependency-scoped invalidation, source-level mapping, append-only lifecycle/evidence records, governance-separated mutation ports and a read-only agent query surface.

The prototype's 12 test methods cover all 14 required adversarial scenarios. Operative 16-transition processing is intentionally stopped by the frozen-input preflight, which detects the BUILD-E02/E03 task/reference/evaluator contradiction. See `results/FROZEN-INPUT-AUDIT.json`.

Decision: **D. HOLD_IMPLEMENTATION_DEFECT**. Model calls: 0. P2-03 is not prepared or executed.
