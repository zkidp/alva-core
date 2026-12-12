# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Phase A Selection Audit

```text
audit date : 2026-08-24
status     : ACQUISITION_AUDITED — POOL OUT OF FROZEN BOUNDS (HOLD)
```

## Frozen-function audit

| check | result |
|---|---|
| 12 sources enumerated in the frozen order | PASS (source_order 1..12) |
| issue scan total order (created_at DESC, issue_number DESC) | PASS |
| TASK_LABEL_MATCH exact vocabulary applied (A first, then B) | PASS |
| JUNK predicate fully mechanical (base regex + QUESTION_FORM + META_OR_CONTRIBUTION + EMPTY_TITLE) | PASS |
| no human title judgment | PASS |
| pre-T0 base commit deterministic (default branch, greatest timestamp < created_at, lex-smallest SHA on tie) | PASS |
| acceptance_test_artifact_exists filename predicate | PASS (12/12) |
| frozen exclusions respected (no SPEC-AVAIL or prior-packet task) | PASS |
| capture-before-selection (12/12 eligible captured before any selection) | PASS |
| pool within frozen bound 8-10 | **FAIL — 12 eligible** |
| selection performed | NO (frozen HOLD rule applied; no discretionary adjustment) |
| semantic obligation content used for selection | NO |
| machine-actionability / expected representability / adapter / outcome used | NO |
| post-enumeration judgment or tie-break | NO |

## Pool-size fact

```text
all 12 frozen sources yielded an eligible candidate; none yielded
NO_CANDIDATE. The mechanical pool is 12, exceeding the frozen upper bound
of 10. Per WORKLOAD-SELECTION.md, this is a protocol-visible HOLD; the pool
was not adjusted.
```

## Non-claims

```text
no claim that the frozen selection function was applied (it was not)
no claim that the interface was exercised
no claim about any candidate's representability or outcome
```
