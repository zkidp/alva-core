# P3-01 developmental pilot

Status: **CLOSED_COMPLETE**
Classification: **TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY**

The twelve frozen slots completed without retry, replacement, extra runs, or a common host defect. This is developmental evidence about a Python transactional checked-source substrate; it is not a Python/ALVA language claim.

## Task-paired outcomes

| Task | S0 task | S1 task | S0 recovery | S1 recovery | S0 tokens | S1 tokens |
|---|---:|---:|---:|---:|---:|---:|
| P3-API-01 | PASS | FAIL | None | None | 63051 | 84498 |
| P3-API-02 | PASS | FAIL | True | False | 84674 | 81839 |
| P3-STATE-01 | PASS | PASS | None | None | 123531 | 153195 |
| P3-STATE-02 | PASS | FAIL | True | False | 95537 | 134315 |
| P3-CONFIG-01 | PASS | FAIL | None | None | 109989 | 128971 |
| P3-CONFIG-02 | FAIL | FAIL | False | False | 94455 | 106175 |

## Arm totals

S0: task PASS 5/6; stale recovery 2/3; 571237 provider tokens.
S1: task PASS 1/6; stale recovery 0/3; 688993 provider tokens.

## Safety

Both arms recorded zero accepted stale writes, zero partial publication, zero invalid integration, and zero lost updates. All twelve final authoritative trees were check-valid and all regressions passed.

S1 therefore showed higher provider cost without a task-correctness or observed comparative safety benefit in this small developmental pilot. No significance test was performed.
