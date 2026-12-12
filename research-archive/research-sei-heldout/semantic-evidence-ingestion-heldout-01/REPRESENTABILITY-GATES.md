# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Representability Gates

## Phase C1 — eligibility

### machine_actionable coding (frozen, byte-pinned from SPEC-AVAIL-00)

```text
machine_actionable = YES iff:
  the COMPLETE semantic content needed to evaluate the frozen obligation is
  deterministically consumable as a checking predicate, relation, or oracle
  WITHOUT a human supplying a missing semantic/domain rule.

machine_actionable = PARTIAL iff:
  some machine-usable semantic content exists, but a human must still
  supply part of the rule/boundary/interpretation.

machine_actionable = NO otherwise:
  no sufficient deterministic checking predicate/relation/oracle can be
  formed from the frozen authoritative semantics.
```

No representability reasoning may influence `machine_actionable` coding.
The frozen `EvidenceRecord` interface remains UNSEEN during C1.

### provenance_sufficient coding (frozen)

```text
provenance_sufficient: YES | NO

YES requires ALL of:
- immutable captured authoritative bytes;
- SHA-256 for those bytes;
- stable task identity;
- capture timestamp;
- repository/project identity;
- frozen base-commit identity when repository context is part of the
  bundle;
- exact evidence location for the obligation.

If any required element is absent: provenance_sufficient = NO.

Representability difficulty is NEVER a reason to code provenance
insufficient.
```

### Eligibility

```text
eligible obligation iff:
  SOURCE_CONSISTENT
  AND machine_actionable = YES
  AND provenance_sufficient = YES.

PARTIAL and NO machine_actionable obligations are fully reported but are
NOT eligible.

A workload with ZERO eligible obligations is NON-CODEABLE (it must not
vacuously PASS).
```

## Phase C2 — held-out representability (four core results per obligation)

```text
generic_interface_representable:  YES | PARTIAL | NO
requires_domain_specific_core_semantics: YES | NO
semantic_loss: NONE | PARTIAL | MATERIAL
provenance_preserved: YES | PARTIAL | NO
```

Also recorded: minimum_checker_facing_payload, target_binding_required,
candidate_evidence_kind, candidate_payload_representation,
adapter_responsibility, alva_core_responsibility, unresolved_information.

## HELD_OUT_OBLIGATION_PASS

```text
iff:
  generic_interface_representable = YES
  AND requires_domain_specific_core_semantics = NO
  AND semantic_loss = NONE
  AND provenance_preserved = YES
  AND no frozen EvidenceRecord field/schema semantics changed.

Any PARTIAL is NOT a PASS.
```

## HELD_OUT_WORKLOAD_PASS

```text
iff:
  eligible_obligations >= 1
  AND EVERY eligible obligation = HELD_OUT_OBLIGATION_PASS.

All eligible obligations must pass; majority is not sufficient (a single
counterexample obligation that requires a core-schema change fails the
workload).
```

## Packet outcome

```text
GENERIC_INGESTION_SHAPE_REPLICATED iff:
  >= 4 of 6 workloads are HELD_OUT_WORKLOAD_PASS
  AND the passing workloads span >= 3 distinct semantic domains
  AND >= 4 of 6 workloads are codeable.

INSUFFICIENT_HELD_OUT_EVIDENCE iff:
  codeable workloads < 4/6.

Otherwise:
  HOLD_GENERIC_INGESTION_SHAPE_NOT_REPLICATED.
```

## Failure discipline (P0)

```text
If a held-out obligation cannot be represented without changing the frozen
common interface:
  DO NOT amend the interface inside this packet.
  Record the failure.
  Any revised interface requires a NEW design/evidence cycle.
```

## Authorization boundary

```text
A successful packet (GENERIC_INGESTION_SHAPE_REPLICATED) authorizes ONLY
the preparation of a minimal implementation spike packet.
It does NOT authorize production implementation or checker expansion.
```
