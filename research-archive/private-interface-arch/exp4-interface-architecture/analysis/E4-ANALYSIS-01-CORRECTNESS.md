# E4 layer 1 — correctness / shortlisting

Analysis unit: task (12 task-arm cells per arm; 2 reps each). Values are
verifier PASS counts.

## Task x arm matrix (PASS / 2)

| task | TEXT | TEXT_VERIFY | HYBRID | FULL_ALVA |
|---|---|---|---|---|
| A01 | 2/2 | 2/2 | 2/2 | 2/2 |
| A02 | 0/2 | 0/2 | 2/2 | 2/2 |
| A03 | 0/2 | 0/2 | 0/2 | 0/2 |
| A04 | 2/2 | 2/2 | 1/2 | 2/2 |
| A05 | 2/2 | 2/2 | 2/2 | 2/2 |
| A06 | 0/2 | 0/2 | 0/2 | 0/2 |
| A07 | 0/2 | 0/2 | 2/2 | 2/2 |
| A08 | 0/2 | 0/2 | 0/2 | 0/2 |
| A09 | 2/2 | 2/2 | 2/2 | 2/2 |
| A10 | 2/2 | 2/2 | 2/2 | 1/2 |
| A11 | 0/2 | 0/2 | 0/2 | 0/2 |
| A12R | 2/2 | 2/2 | 2/2 | 2/2 |
| total | 12/24 | 12/24 | 15/24 | 15/24 |

## Overall arm rate

```text
TEXT        12/24 = 50.0%
TEXT_VERIFY 12/24 = 50.0%
HYBRID      15/24 = 62.5%
FULL_ALVA   15/24 = 62.5%
```

## AFFORDANCE-APPLICABLE (A02, A05, A06, A07, A09, A10) vs NEUTRAL

| group | TEXT | TEXT_VERIFY | HYBRID | FULL_ALVA |
|---|---|---|---|---|
| APPLICABLE (12 cells/arm) | 6 (50%) | 6 (50%) | **10 (83.3%)** | **9 (75%)** |
| NEUTRAL (12 cells/arm) | 6 (50%) | 6 (50%) | 5 (41.7%) | 6 (50%) |

## Coordination level (LOW=A01-04, MID=A05-08, HIGH=A09-12R)

| level | TEXT | TEXT_VERIFY | HYBRID | FULL_ALVA |
|---|---|---|---|---|
| LOW (8 cells/arm) | 4 | 4 | 5 | **6** |
| MID (8 cells/arm) | 2 | 2 | **4** | **4** |
| HIGH (8 cells/arm) | **6** | **6** | **6** | 5 |

No monotonic `dependent_sites -> structured-interface benefit` trend.
E3's exploratory coordination-burden moderator is **not prospectively
replicated** (descriptive observation; no causal claim).

## Task-level paired contrasts (per-task PASS delta, task = unit, n=12)

| contrast | net | tasks improved | tasks worsened |
|---|---|---|---|
| TEXT -> TEXT_VERIFY | 0 | (none) | (none) |
| TEXT -> HYBRID | +3 | A02 (+2), A07 (+2) | A04 (-1) |
| TEXT -> FULL_ALVA | +3 | A02 (+2), A07 (+2) | A10 (-1) |
| TEXT_VERIFY -> HYBRID | +3 | A02 (+2), A07 (+2) | A04 (-1) |
| TEXT_VERIFY -> FULL_ALVA | +3 | A02 (+2), A07 (+2) | A10 (-1) |
| HYBRID -> FULL_ALVA | 0 | A04 (+1) | A10 (-1) |

The HYBRID/FULL advantage over TEXT is fully concentrated in A02/A07
(set_effect tasks); the only losses are single-cell decrements on A04
(HYBRID) and A10 (FULL_ALVA).

## Systematic failure cluster (descriptive, not yet explained)

```text
A03, A06, A08, A11: 0/8 each (all arms, both reps) = 32 verifier FAIL
share of all 42 FAILs: 32/42 = 76.2%
```

Interpretation is deferred to the POST-HOC EXPLORATORY phase.
