# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — C2 Representability: W1-1

```text
obligation      : W1-1 — Result.Uint() must not silently overflow
source          : phase-b/W1-OBLIGATIONS.md
eligible        : YES (C1: machine_actionable = YES, provenance_sufficient = YES)
frozen interface: INTERFACE-LOCK.md (pins discovery COMMON-INTERFACE-SHAPE.md
                  58A4FF62E60347F58D28481FD847BC1ECD51B05C6EE0D6B5A3C03D8E7D947835)
```

## C2 fields

```text
minimum_checker_facing_payload:
  adapter-owned typed predicate payload:
  {
    numeric_literal: "18446744073709551616",
    rule_handle: "numeric_overflow_rejected",
    predicate: "parsing numeric literal L into uint64 must return ok=false
                when L > MaxUint64, so Result.Uint() falls back to float
                conversion instead of returning a wrapped value",
    instance: { "val": 18446744073709551616 } -> Uint() must not return
              0-with-ok=true
  }

target_binding_required: YES
  (binds to the gjson numeric-parse path / Result.Uint() entity in the
   target program; represented as a generic EntityRef)

candidate_evidence_kind: predicate (primary) + example (reproduction)

candidate_payload_representation:
  structured, adapter-owned typed payload (numeric literal + expected
  outcome + predicate parameters), exposed to the ALVA core only as an
  opaque PayloadRef

adapter_responsibility:
  JSON-number adapter: parse the numeric literal; evaluate the uint64-
  overflow predicate; bind the target entity; expose the typed predicate
  result at the checker-facing boundary

alva_core_responsibility:
  route the EvidenceRecord generically (target_entity, provenance,
  evidence_id, kind, status, adapter_identity/version, relation_handle
  dispatch, PayloadRef); NO numeric/overflow vocabulary enters the core

generic_interface_representable: YES
  under the frozen non-trivial standard:
  1. binds evidence to an ALVA target/entity (EntityRef)      — satisfied
  2. preserves provenance and evidence identity (ProvenanceRef) — satisfied
  3. identifies adapter/relation for interpretation
     (adapter_identity, adapter_version, relation_handle)      — satisfied
  4. routes a typed predicate payload through the same generic shape
     (kind, status, PayloadRef -> adapter boundary)            — satisfied
  5. no workload/domain-specific fields or branches added to the ALVA-side
     core interface                                           — satisfied
  The payload is a typed adapter-owned predicate payload, NOT a raw
  untyped blob.

requires_domain_specific_core_semantics: NO
  (uint64/overflow semantics live entirely inside the adapter-owned typed
   payload; the core sees only generic EvidenceRecord fields)

semantic_loss: NONE
  (rule, instance, and provenance are fully representable; nothing is
   dropped or approximated)

provenance_preserved: YES
  (obligation record, bundle hash, issue identity, base commit carried in
   ProvenanceRef)

unresolved_information:
  - the exact float64 value produced by the fallback path is not specified
    by the frozen obligation (not required for representability);
  - nothing else is unresolved for the frozen W1-1 proposition.
```

## HELD_OUT_OBLIGATION_PASS

```text
generic_interface_representable        = YES
requires_domain_specific_core_semantics = NO
semantic_loss                           = NONE
provenance_preserved                    = YES
frozen EvidenceRecord schema unchanged  = YES

=> PASS
```

## Loophole guards applied

```text
no integer_range / uint64 / overflow field added to the core-facing schema
  (these terms exist only inside the adapter-owned typed payload);
YES is not justified by "PayloadRef can store arbitrary bytes" — the
  non-trivial standard (target binding, provenance identity, adapter/
  relation responsibility, typed payload routing, no domain core branch)
  is applied and satisfied.
```
