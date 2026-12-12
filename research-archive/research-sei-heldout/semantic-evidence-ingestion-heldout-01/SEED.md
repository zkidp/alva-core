# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Seed

```text
status : PACKET_DRAFT (confirmatory held-out evidence packet)
date   : 2026-08-24
branch : codex/semantic-evidence-ingestion-heldout-01
```

## Relation to HELDOUT-00

```text
HELDOUT-00 closed as SEMANTIC_EVIDENCE_INGESTION_HELDOUT_00_CLOSED_PHASE_A_HOLD
(tag semantic-evidence-ingestion-heldout-00-closed):
  acquisition produced 12 eligible candidates vs frozen bound 8-10;
  representability NOT evaluated; confirmatory evidence NONE.

HELDOUT-01 inherits (byte-identical, unmodified):
  - frozen EvidenceRecord interface (INTERFACE-LOCK.md);
  - Phase B extraction discipline (EXTRACTION-RULES.md);
  - C1 eligibility / C2 representability / packet gates
    (REPRESENTABILITY-GATES.md).

HELDOUT-01 redesigns ONLY the Phase A acquisition layer (no upper bound on
the eligible pool).
```

## Confirmatory question

> Can the frozen generic evidence-interface contract losslessly represent
> machine-actionable semantic obligations from NEW independent held-out
> workloads, preserve provenance, and avoid domain-specific ALVA-core
> semantics?

## Non-claims

```text
not a claim that ingestion is implemented
not a claim that the checker can see or check anything
not a claim that HELDOUT-00's HOLD was an interface failure
```
