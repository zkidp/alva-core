# P3-03 transparent transactional substrate developmental pilot

Status: **CLOSED_COMPLETE**
Classification: **MIXED_TRANSPARENT_SUBSTRATE_EFFECT**

All twelve frozen slots completed in the predeclared order without retry, replacement, extra runs, or a common host defect. This is developmental evidence; no significance test or language-superiority claim is made.

## Task-paired outcomes

| Task | S0 task | S1 task | S0 recovery | S1 recovery | S0 tokens | S1 tokens |
|---|---:|---:|---:|---:|---:|---:|
| P3T-API-03 | PASS | FAIL | None | None | 92656 | 95216 |
| P3T-API-04 | FAIL | FAIL | False | False | 106668 | 90503 |
| P3T-STATE-03 | FAIL | FAIL | None | None | 169090 | 147475 |
| P3T-STATE-04 | PASS | PASS | True | True | 27862 | 47749 |
| P3T-CONFIG-03 | FAIL | FAIL | None | None | 126832 | 99051 |
| P3T-CONFIG-04 | FAIL | FAIL | False | False | 83689 | 83347 |

## Arm totals

S0: task PASS 2/6; concurrent recovery 1/3; 606797 provider tokens.
S1: task PASS 1/6; concurrent recovery 1/3; 563341 provider tokens.

## Mechanical safety and burden

Both arms recorded zero accepted stale writes, partial publications, invalid integrations, and lost updates. All final authoritative trees were check-valid and all regressions passed. S1 performed three automatic exact-replay attempts, all successful, and exposed zero explicit transaction-lifecycle calls or visible substrate-specific failures.

S1 matched S0 on five task pairs and was worse on API-03; it used fewer total provider tokens overall. This combination is classified as mixed rather than as a utility or safety-only signal.
