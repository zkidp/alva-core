# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase A Selection Audit

```text
audit date : 2026-08-24
status     : PHASE_A_AUDITED
```

## Frozen-function audit

| check | result |
|---|---|
| 12 sources enumerated in frozen order | PASS (source_order 1..12) |
| issue scan total order (created_at DESC, issue_number DESC) | PASS |
| TASK_LABEL_MATCH exact vocabulary (A first, then B) | PASS |
| JUNK predicate fully mechanical (base regex + QUESTION_FORM + META_OR_CONTRIBUTION + EMPTY_TITLE) | PASS |
| no human title judgment | PASS |
| pre-T0 base commit deterministic (default branch, greatest timestamp < created_at, lex-smallest SHA on tie) | PASS |
| acceptance_test_artifact_exists filename predicate | PASS |
| frozen exclusions respected | PASS |
| Phase-A independence operational (identity/source-repo only; no semantic variant judgment) | PASS |
| capture-before-selection (9/9 before any selection) | PASS |
| pool NO upper bound; all eligible retained | PASS (9 retained) |
| eligible < 6 -> HOLD check | N/A (9 >= 6) |
| deterministic selection: exactly 6, >=3 domains, max 2/domain | PASS (6 selected, 4 domains, max 2/domain) |
| no discretionary tie-break | PASS |
| semantic obligation content used for selection | NO |
| machine-actionability / representability / adapter / outcome used | NO |

## Arithmetic re-check

```text
selected domains:
  serialization/parsing x2 (C01, C02)
  validation x2 (C03, C04)
  data-structure/algorithm x1 (C05)
  build/tooling x1 (C06)
distinct domains = 4 (>= 3) ; max per domain = 2 ; exactly 6 selected
```

## Non-claims

```text
no claim that the interface was exercised (Phase B/C not started)
no claim about any candidate's representability or outcome
no claim that NO_CANDIDATE sources imply absence of eligible tasks in those
repositories beyond the frozen mechanical screen
```
