# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — C2 Representability: W1-2

```text
obligation      : W1-2 — Result.Int() must not silently overflow
source          : phase-b/W1-OBLIGATIONS.md
eligible        : YES (C1: machine_actionable = YES, provenance_sufficient = YES)
frozen interface: INTERFACE-LOCK.md (58A4FF62E60347F58D28481FD847BC1ECD51B05C6EE0D6B5A3C03D8E7D947835)
```

## C2 fields

```text
minimum_checker_facing_payload:
  adapter-owned typed predicate payload:
  {
    numeric_literal: "18446744073709551616",
    rule_handle: "signed_overflow_rejected",
    predicate: "parsing numeric literal L into int64 must return ok=false
                when L exceeds the int64 representable range, so
                Result.Int() falls back to float conversion instead of
                returning a wrapped value",
    instance: { "val": 18446744073709551616 } -> Int() must not return
              0-with-ok=true
  }

target_binding_required: YES
  (binds to the gjson numeric-parse path / Result.Int() entity; generic
   EntityRef)

candidate_evidence_kind: predicate (primary) + example (reproduction)

candidate_payload_representation:
  structured, adapter-owned typed payload, exposed to the ALVA core only as
  an opaque PayloadRef

adapter_responsibility:
  JSON-number adapter: parse the numeric literal; evaluate the int64-
  overflow predicate; bind the target entity; expose the typed predicate
  result

alva_core_responsibility:
  generic routing only (as W1-1); NO signed/overflow vocabulary in the core

generic_interface_representable: YES
  (same non-trivial standard as W1-1; all five conditions satisfied; typed
   adapter-owned payload, not a raw untyped blob)

requires_domain_specific_core_semantics: NO

semantic_loss: NONE

provenance_preserved: YES

unresolved_information:
  - the exact float64 value produced by the fallback path is not specified
    by the frozen obligation (not required for representability);
  - nothing else is unresolved for the frozen W1-2 proposition.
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
no int64 / overflow / signed-range field added to the core-facing schema
  (adapter-owned payload only);
YES is not justified by arbitrary-bytes PayloadRef; the non-trivial
  standard is applied and satisfied.
```
