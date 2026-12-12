# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B Obligation Denominator

```text
status : DENOMINATOR_FROZEN (Phase C1/C2 not started)
```

## Obligation counts

| workload | obligations | SOURCE_CONSISTENT | SOURCE_CONFLICT | SOURCE_AMBIGUOUS |
|---|---|---|---|---|
| W1 | 2 | 2 | 0 | 0 |
| W2 | 2 | 2 | 0 | 0 |
| W3 | 1 | 1 | 0 | 0 |
| W4 | 0 | 0 | 0 | 0 |
| W5 | 1 | 1 | 0 | 0 |
| W6 | 1 | 1 | 0 | 0 |
| **total** | **7** | **7** | **0** | **0** |

## Denominator facts

```text
total obligations           : 7
per-workload                : W1=2 W2=2 W3=1 W4=0 W5=1 W6=1
SOURCE_CONSISTENT           : 7
SOURCE_CONFLICT             : 0
SOURCE_AMBIGUOUS            : 0
workloads with 0 obligations: 1 (W4 — usage question, NON_NORMATIVE)
```

W4 has zero obligations and will be NON-CODEABLE under the frozen Phase-C1
eligibility rules (zero eligible obligations must not vacuously PASS).

## Not coded in Phase B

```text
machine_actionable_pre_T0    : NOT coded (Phase C1)
provenance_sufficient        : NOT coded (Phase C1)
generic_interface_representable : NOT coded (Phase C2)
requires_domain_specific_core_semantics : NOT coded (Phase C2)
semantic_loss / provenance_preserved    : NOT coded (Phase C2)
frozen EvidenceRecord        : NOT viewed
```
