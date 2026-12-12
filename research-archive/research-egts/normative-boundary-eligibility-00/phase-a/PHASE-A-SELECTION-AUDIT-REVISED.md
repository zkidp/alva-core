# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Phase A Selection Audit (Revised)

```text
audit date : 2026-08-24
status     : PHASE_A_AUDIT_REVISED (corrected scanner re-execution)
```

## Frozen-function audit (corrected tool)

| check | result |
|---|---|
| 27 sources enumerated in frozen order | PASS |
| issue scan total order (created_at DESC, issue_number DESC) | PASS |
| TASK_LABEL_MATCH + JUNK predicate | PASS |
| FIRST issue surviving ALL screens (JUNK + base commit + acceptance + exclusions) | PASS (tool corrected) |
| pre-T0 base commit (default branch, COMMITTER timestamp < created_at, lex-smallest SHA tie) | PASS |
| acceptance_test_artifact_exists filename predicate | PASS |
| capture-before-selection (24/24 before any selection) | PASS |
| per-domain exactly 2 eligible (first two in frozen within-domain order) | PASS (9/9 domains) |
| 18 distinct repositories | PASS |
| funnel/boundary-class inspection during selection | NO |
| post-enumeration judgment / tie-break | NO |
| domain-quota HOLD | N/A (all 9 domains >= 2 eligible) |

## Execution notes

```text
- santhosh-tekuri/jsonschema: corrected scanner found issue #261
  (pre-T0 base commit + acceptance artifacts); previously missed by the
  first-non-JUNK bug. Outcome-bearing change (validation domain W4).
- mileusna/ical: HTTP 404 (repository does not exist) -> NO_CANDIDATE
  (execution-time source-availability; date-time quota unaffected).
- square/go-jose (archived, 0 open issues), zoumo/goset: no issue survives
  all frozen screens.
```

## Generic implementation equivalence

```text
corrected tool now implements the frozen total function:
first issue surviving ALL screens, per source.
```
