# SPEC-ACTIONABILITY-00 — Discovery Freeze (Revised)

```text
status            : DISCOVERY_REVISED — READY_FOR_REVIEW
freeze_date       : 2026-08-24
branch            : codex/spec-actionability-00
protocol_freeze   : PROTOCOL-FREEZE.md (26ee9e2)
original_freeze   : DISCOVERY-FREEZE.md (d44b11d; retained as history)
erratum           : DISCOVERY-COMPLETENESS-ERRATUM.md
```

## Record hashes

```text
DISCOVERY-COMPLETENESS-ERRATUM.md : C06C3230778172B14EEBD9BFBD11F68DFCD1037FF9697E481F211E7503313DD3
DISCOVERY-AUDIT-REVISED.md        : C258488E8F9652E5C14C5439639F3002A4E3A29A2FC53603F7DF49ED10F62BEB
```

## Revised aggregate result (A/B/C/D)

```text
A = COMPLETE_FROM_EXISTING_EVIDENCE      = 0
B = PARTIAL_AFTER_BINDING                = 1  (W5-1)
C = NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE = 4  (W2-1, W2-2, W3-1, W6-1)
D = UNKNOWN                              = 0
```

## Frozen facts (revised)

```text
dominant missing class : MISSING_DOMAIN_BOUNDARY (3/5)
deterministic binding value : 1/5 (W5-1, partial oracle only)
0/5 obligations become machine_actionable=YES from frozen evidence alone
external normative capture : none (no corpus delegation)
model discipline : respected
implementation / adapters / checker / core : NO
```

## Interpretation boundary (revised)

```text
Binding has LOCAL value (1/5: W5-1 partial regression oracle) but is NOT
the dominant answer: 4/5 are blocked by genuinely missing normative
semantics, of which 3/5 specifically lack a domain boundary. This informs
— it does not decide — whether a normative-boundary/contract-surfacing
research line is warranted. No capability implementation is authorized.
HELDOUT-02 remains a future verification tool gated on >=4/6
machine_actionable=YES in NEW independent workloads.
```

## Stop condition

```text
Stop for protocol-owner review of the revised aggregate and the next
research-line decision.
```

```text
DISCOVERY_REVISED — READY_FOR_REVIEW
```
