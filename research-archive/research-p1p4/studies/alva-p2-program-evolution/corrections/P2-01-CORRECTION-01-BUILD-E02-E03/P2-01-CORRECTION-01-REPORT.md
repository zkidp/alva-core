# P2-01 Workload Correction 01 — BUILD-E02/E03

Status: **FROZEN / PASS**. Historical P2-01 and the P2-02 HOLD remain byte-for-byte unchanged.

The actual frozen reference sequence is retained: BUILD-E02 changes `format_stage` behavior (`api:BUILT` preserved, `api:error` added); BUILD-E03 introduces `render_stage`, moves the primary dependent, preserves behavior and retains the compatibility wrapper. Correction 01 supersedes only two task records, four obligation definitions/histories, and five downstream active/retirement projections.

- Projects/transitions: 2 / 16
- Reference transitions changed: 0
- Evaluator semantics changed: 0
- Obligations before/after: 32 / 32
- Retired before/after: 6 / 6
- Qualification: 16 PASS / 0 FAIL
- Old broken fixture: correctly rejected
- Model calls: 0

The explicit resolver uses `EXPLICIT_RECORD_BINDING`; no latest-wins rule exists. P2-02 remains HOLD and is not replayed. P2-03 is not started.
