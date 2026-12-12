# SPEC-ACTIONABILITY-00 — Seed

```text
status : PACKET_DRAFT (diagnostic discovery packet; no production code)
date   : 2026-08-24
branch : codex/spec-actionability-00
```

## One-line direction

> The binding constraint is not the generic ingestion interface; it is
> whether real-world semantic obligations can be turned, before
> implementation, into complete machine-consumable predicates/relations/
> oracles. The next research focus is machine-actionability of specification
> evidence and how existing evidence sources can complete PARTIAL
> obligations WITHOUT guessing semantics.

## Evidence basis (all frozen)

```text
HELDOUT-01 (CLOSED / INSUFFICIENT_HELD_OUT_EVIDENCE):
  7 obligations: machine_actionable YES=2, PARTIAL=5, NO=0.
  PARTIAL obligations share a pattern: some machine-consumable information
  exists, but one decisive semantic evidence is missing:
    W2-1  missing complete grammar boundary for "mid-construct"
    W2-2  missing complete API/grammar semantics for resume
    W3-1  missing complete driver.Valuer unwrapping rule boundary
    W5-1  missing complete before/after observable-behavior oracle
    W6-1  missing triggering reproducer/input

Discovery line (semantic-evidence-ingestion-00):
  W3-1/W3-2/W4-1 representable via the frozen generic interface (design
  representability only).
```

## Non-claims

```text
not an authorization to implement EvidenceRecord / ingestion
not a claim that the generic interface failed (it was not falsified)
not a claim that LLMs may invent missing semantics
```
