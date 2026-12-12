# Corrected decision-support view (96-run composite)

> Status: **POST-HOC corrected dataset — NOT the preregistered
> tournament**. For architecture shortlisting support only.
> Components: original E4 8 non-defective tasks (64 runs) + E4R 4 repaired
> tasks (32 runs) = 96 runs.

## Components

| component | runs | basis |
|---|---|---|
| E4 non-defective tasks | 64 | A01, A02, A04, A05, A07, A09, A10, A12R (frozen archive `e9ab8f4d...`) |
| E4R repaired tasks | 32 | A03, A06, A08, A11 (frozen archive `3f9bc340...`) |

## Arm pass rates

| arm | E4 non-defective (64) | E4R (32) | composite (96) |
|---|---:|---:|---:|
| TEXT | 12/16 = 75.0% | 4/8 = 50.0% | 16/24 = 66.7% |
| TEXT_VERIFY | 12/16 = 75.0% | 4/8 = 50.0% | 16/24 = 66.7% |
| HYBRID | **15/16 = 93.75%** | 4/8 = 50.0% | **19/24 = 79.2%** |
| FULL_ALVA | **15/16 = 93.75%** | 3/8 = 37.5% | 18/24 = 75.0% |

## Per-task matrix (composite, PASS / 2)

| task | TEXT | TEXT_VERIFY | HYBRID | FULL_ALVA | origin |
|---|---|---|---|---|---|
| A01 | 2/2 | 2/2 | 2/2 | 2/2 | E4 |
| A02 | 0/2 | 0/2 | 2/2 | 2/2 | E4 |
| A03 | 2/2 | 2/2 | 2/2 | 0/2 | E4R |
| A04 | 2/2 | 2/2 | 1/2 | 2/2 | E4 |
| A05 | 2/2 | 2/2 | 2/2 | 2/2 | E4 |
| A06 | 2/2 | 2/2 | 2/2 | 2/2 | E4R |
| A07 | 0/2 | 0/2 | 2/2 | 2/2 | E4 |
| A08 | 0/2 | 0/2 | 0/2 | 1/2 | E4R |
| A09 | 2/2 | 2/2 | 2/2 | 2/2 | E4 |
| A10 | 2/2 | 2/2 | 2/2 | 1/2 | E4 |
| A11 | 0/2 | 0/2 | 0/2 | 0/2 | E4R |
| A12R | 2/2 | 2/2 | 2/2 | 2/2 | E4 |

## Reading rules

- This view does not replace the preregistered E4 96-run (54/42, frozen).
- A06 flipping to 8/8 shows that task's original 0/8 was authoring-driven.
- A08 (1/8) and A11 (0/8) remaining near-zero in E4R shows those failures
  are not purely authoring defects; they are NOT explained by this view and
  are deferred to trajectory-level post-hoc analysis.
- No architecture verdict is drawn from this composite alone.
