# SEMANTIC-EVIDENCE-INGESTION-00 — Seed

```text
status : PACKET_DRAFT (design/evidence packet; no code)
date   : 2026-08-24
```

## One-line direction

> Alva should not grow domain-specific rules into the language core and
> should not stack checker rules; it should first gain the ability to
> receive, store, track, and expose external semantic rules (Semantic
> Evidence IR), so that known / partially actionable / ambiguous / missing
> semantics are visible to agents before they edit a program.

## Evidence basis (all frozen)

```text
SPEC-AVAIL-00 (CLOSED / MIXED):
  7/7 adjudicable obligations: checker visibility = NO,
  checker relation support = NO; CHECKING_CAPABILITY_BLOCKED = 0;
  only W3 is INGESTION_DOMINANT (1/6 workloads);
  packet outcome MIXED.
  machine_actionable (erratum-corrected): YES=3 (W3-1, W3-2, W4-1),
  PARTIAL=4 (W2-1, W4-2, W5-2, W6-1), NO=0.

Paper-2 (LANGUAGE-EVIDENCE-01): no evidence to expand the language core.
BEHAVIORAL-ABSTRACTION-00: no replicated behavioral-parameterization
pressure (HOLD).
SPEC-WEIGHT-00: specification availability precedes specification checking
(HOLD).
```

## What this packet is NOT

```text
not a confirmatory workload for any interface design
not an authorization to write code
not a claim that ingestion is the only correct direction (MIXED forbids that)
```
