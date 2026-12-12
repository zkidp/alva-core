# Golden-pair specification (E3)

Purpose: mechanically prove that the HIGH compound operation is a
deterministic composition of LOW primitives and introduces no new program
semantics or validation power.

## Fixtures

- A small frozen set of representative fixtures covering: one-arg and
  multi-arg signature changes; zero / one / many callers; nested call
  positions; callers in other modules; invalid inputs (unknown entity,
  ambiguous handle, incompatible types).
- Fixtures are recorded with content digests before and after.

## Layers

### 1. Success equivalence

```text
HIGH:  migrate_signature(...)  -> check -> commit
LOW :  fixed primitive sequence (resolve -> construct -> replace ->
       migrate callers)        -> check -> commit

compare:
  final authoritative graph / content digest  (semantic_hash)
  revision identity of touched entities       (HARD gate)
```

**Confirmed (2026-08-26, alva-core):** revision identity is
operation-history-independent content addressing. `compute_revision` hashes
only the canonical node content (kind + fields + slots), and
`rebuild_revisions` recomputes bottom-up so unchanged subtrees keep
identical revisions. There is NO sequence / generation / transaction
history encoded in the hash.

Therefore revision equality is a **hard gate**: HIGH and LOW producing the
same final authoritative content MUST yield identical entity-head
revisions. Compare the **final reachable state** (module heads and their
revisions + `semantic_hash`), NOT the full in-memory node map: sessions may
retain unreachable historical revisions, and those are out of scope.

### 2. Validation equivalence

```text
compare check result and diagnostics:
  HIGH check diagnostics == LOW check diagnostics
  commit admissibility identical
```

### 3. Failure equivalence

```text
invalid / missing / ambiguous inputs:
  HIGH must hit the SAME semantic restrictions as LOW
  (no bypass, no new rejection surface)
```

## Recording

- Each golden pair stored as JSON: fixture digest, HIGH inputs, LOW
  sequence, expected digests/check/commit outcomes.
- `scripts/golden_pair_check.py` runs the comparisons once the compound
  operation exists; until then it reports `SKIPPED (awaiting implementation)`.

## Known edge case: content-addressed node sharing

If two call sites are textually identical expressions, AIR content
addressing shares a single call node between them. Mutating that node
updates every sharing site, so "migrate only the sites in module A" is
unrepresentable at the node level in that case. This is a property of the
representation, and the LOW primitive sequence (add_call_arg on the shared
revision) behaves identically. Golden fixtures therefore keep call sites
textually distinct (as real code usually does); the shared-node case is
documented as a representation-level limitation, not silently papered over.
