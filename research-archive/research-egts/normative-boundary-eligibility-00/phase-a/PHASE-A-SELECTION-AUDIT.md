# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Phase A Selection Audit

```text
audit date : 2026-08-24
status     : PHASE_A_AUDITED
```

## Frozen-function audit

| check | result |
|---|---|
| 27 sources enumerated in frozen order | PASS |
| issue scan total order (created_at DESC, issue_number DESC) | PASS |
| TASK_LABEL_MATCH + JUNK predicate (byte-pinned mechanics) | PASS |
| pre-T0 base commit (default branch, COMMITTER timestamp < created_at, lex-smallest SHA tie) | PASS |
| acceptance_test_artifact_exists filename predicate | PASS |
| capture-before-selection (23/23 before any selection) | PASS |
| per-domain exactly 2 eligible (first two in frozen within-domain order) | PASS (9/9 domains) |
| 18 distinct repositories | PASS |
| funnel/boundary-class inspection during selection | NO |
| post-enumeration judgment / tie-break | NO |
| domain-quota HOLD | N/A (all 9 domains >= 2 eligible) |

## Execution notes

```text
- mileusna/ical returned HTTP 404 (repository does not exist); the frozen
  universe contained one invalid source entry. The tool was hardened to
  treat 404 as NO_CANDIDATE (reason: repository not found) instead of
  crashing. date-time still yielded 2 eligible workloads (dateparse, gronx),
  so the quota was satisfied.
- square/go-jose (archived, 0 open issues) and zoumo/goset: no issue
  survives all frozen screens.
- santhosh-tekuri/jsonschema: no pre-T0 base commit for the first
  surviving issue.
```

## Non-claims

```text
no claim about any workload's funnel class (later phase)
no claim about eligibility prevalence
```
