# C4.4 - Frozen TV32 matched comparison (TEXT / TV / HYBRID)

Exact frozen TV32 subset (32 tasks x 3 arms x 3 reps; 96 sessions per arm).

| Arm | PASS | Total | PASS rate | Median tokens | Median turns | Median tools |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TEXT | 77 | 96 | 0.802 | 57952.5 | 21.5 | 20.5 |
| HYBRID | 80 | 96 | 0.833 | 58699.5 | 21.0 | 20.0 |
| TV | 80 | 96 | 0.833 | 70008.5 | 24.0 | 23.0 |

| Family | TEXT | HYBRID | TV |
| --- | ---: | ---: | ---: |
| set_effect | 12/24 | 12/24 | 11/24 |
| rename_entity | 24/24 | 24/24 | 24/24 |
| migrate_signature | 17/24 | 20/24 | 21/24 |
| neutral | 24/24 | 24/24 | 24/24 |

Interpretation boundary: this does not show that semantic observation is better than semantic mutation. Permitted hypothesis: low-cost semantic observation may capture useful structural information without mutation. TV cost is reported directly (median tokens/turns/tools above); the current TV implementation is not low-cost.

## C001-excluded sensitivity (D0.1)

C001 is a frozen TV32 member whose formal sessions are unevaluable due to a verifier defect (C1: CONCRETE_REFERENCE_VERIFIER_DEFECT). Re-reporting the TV32 matched comparison with C001 excluded (31 tasks x 3 arms x 3 reps = 93 sessions per arm):

| Arm | PASS | Total | PASS rate | Median tokens | Median turns | Median tools |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TEXT | 77 | 93 | 0.828 | 56565.0 | 21.0 | 20.0 |
| HYBRID | 80 | 93 | 0.860 | 55842.0 | 21.0 | 20.0 |
| TV | 80 | 93 | 0.860 | 66196.0 | 23.0 | 22.0 |

Correctness ordering is unchanged (HYBRID = TV > TEXT); only the denominator changed. TV remains the most expensive arm after exclusion (median tokens 66,196 vs 55,842-56,565).
