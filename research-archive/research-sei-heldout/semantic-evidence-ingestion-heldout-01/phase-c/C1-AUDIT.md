# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase C1 Coding Audit

```text
audit date : 2026-08-24
status     : C1_AUDITED
```

## Boundary audit

| check | result |
|---|---|
| coded the 7 frozen obligations only | PASS |
| W4 (0 obligations) recorded as NON-CODEABLE; no fabricated C1 record | PASS |
| machine_actionable used the frozen YES/PARTIAL/NO definition | PASS |
| provenance_sufficient used the frozen 7-element definition | PASS |
| eligibility = SOURCE_CONSISTENT AND machine_actionable=YES AND provenance_sufficient=YES | PASS |
| EvidenceRecord / INTERFACE-LOCK viewed during C1 | **NO** |
| representability reasoning used | NO |
| adapter / relation_handle design | NO |
| semantic_loss / provenance_preserved coded | NO |
| PARTIAL rounded to YES/NO | NO |
| provenance_sufficient affected by representability difficulty | NO |
| checker/core/compiler changed | NO |

## Coding consistency

```text
All 7 obligations: provenance_sufficient = YES
  (every captured bundle carries bytes, SHA-256, stable identity, capture
   timestamp, repo identity, base commit, exact evidence location).

machine_actionable:
  YES    = 2 (W1-1, W1-2) — fully specified deterministic rules with
           concrete inputs and expected outcomes in the authoritative body
  PARTIAL= 5 (W2-1, W2-2, W3-1, W5-1, W6-1) — concrete cases checkable,
           general rule/boundary/trigger requires human-supplied domain
           or reproduction information
  NO     = 0
```

## Non-claims

```text
no claim about representability (Phase C2)
no claim about the packet outcome
no claim that PARTIAL obligations fail the interface (not yet evaluated)
```
