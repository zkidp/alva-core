# E3 headline results (frozen analysis)

Status: confirmatory analysis of the 96 formal runs (all attempt 1, termination=OK, integrity PASS). Pre-registered hash `7e8c3941...` (alva-core `cdb55a5`).

## Four-cell verdict

| condition | result |
|---|---|
| A1 direction / exact sign-flip test | mean Δ = -2.167, median = -0.250, p = 0.2837 (two-sided, 4096 permutations) |
| A2 specificity test | statistic = -3.278, p = 0.2290 (two-sided, 2704156 valid permutations) |
| Guardrail B comparable | task-level mean B_delta = -0.062, median = 0.000, sign-test p = 0.6875 |
| SESOI (≥1 call AND ≥25% on matched) | absolute reduction = 2.167 calls (≥1: True), relative = 19.7% (≥25%: False) -> NOT MEET |

## Key numbers

- A1 evaluable matched tasks: 12 / 12 (non-evaluable: none)
- A2 evaluable tasks: 21 / 24 (non-evaluable: ['N03', 'N07', 'N11'])
- Guardrail B run-level P(window|arm,group): HIGH-matched=1.00[0.86,1.00], HIGH-neutral=0.62[0.41,0.81], LOW-matched=1.00[0.86,1.00], LOW-neutral=0.75[0.53,0.90]
- Hidden-verifier pass rate: matched-LOW=1.00, matched-HIGH=1.00, neutral-LOW=1.00, neutral-HIGH=1.00
- Estimated API cost: $0.6697 total (96 runs)

## SESOI detail (matched, task-level conditional means)

```text
mean LOW matched churn  = 11.0000
mean HIGH matched churn = 8.8333
absolute reduction      = 2.1667 calls
relative reduction      = 19.7%
practically meaningful  = False
```

Interpretation rule (frozen): 'HIGH reduces churn' is NOT claimed from A1 alone; the granularity-specific claim requires A2 with Guardrail B comparable across arms.

## Figures

- `figures/E3-1_task_paired_churn.png`
- `figures/E3-2_matched_vs_neutral_delta.png`
- `figures/E3-3_guardrail_B.png`
- `figures/E3-4_churn_composition.png`
