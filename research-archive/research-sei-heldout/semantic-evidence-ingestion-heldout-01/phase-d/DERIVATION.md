# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase D Derivation

```text
status         : DERIVATION_COMPLETE
date           : 2026-08-24
authorization  : SEMANTIC_EVIDENCE_INGESTION_HELDOUT_01_PHASE_D_AUTHORIZED
```

## Inputs (frozen C1 + C2)

```text
eligible obligations per workload:
  W1 = 2 (W1-1, W1-2)   W2 = 0   W3 = 0   W4 = 0   W5 = 0   W6 = 0

HELD_OUT_OBLIGATION_PASS (C2):
  W1-1 = YES   W1-2 = YES
```

## Workload derivation

| workload | eligible obligations | obligation PASS | workload status |
|---|---|---|---|
| W1 | 2 | 2/2 | HELD_OUT_WORKLOAD_PASS |
| W2 | 0 | — | NON-CODEABLE |
| W3 | 0 | — | NON-CODEABLE |
| W4 | 0 (denominator 0) | — | NON-CODEABLE |
| W5 | 0 | — | NON-CODEABLE |
| W6 | 0 | — | NON-CODEABLE |

```text
codeable workloads = 1/6
passing workloads  = 1/6
```

## Packet gate application (frozen)

```text
GENERIC_INGESTION_SHAPE_REPLICATED iff:
  >=4/6 workloads PASS across >=3 domains AND >=4/6 codeable
  -> NOT MET (1/6 codeable, 1/6 PASS)

INSUFFICIENT_HELD_OUT_EVIDENCE iff:
  codeable workloads < 4/6
  -> MET (1/6 < 4/6)
```

```text
terminal = INSUFFICIENT_HELD_OUT_EVIDENCE
```

The gate is applied mechanically; no judgmental coding was performed in
Phase D.
