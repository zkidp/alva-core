# E4 layer 3 — cost (conditional on correctness)

## All runs (24 cells per arm)

| arm | prompt | cached | cache_write | uncached-rest | completion | reasoning | turns | wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TEXT | 410,709 | 296,208 | 53,224 | 61,277 | 36,271 | 16,055 | 246 | 668.6s |
| TEXT_VERIFY | 1,493,825 | 1,289,374 | 118,677 | 85,774 | 56,348 | 28,571 | 512 | 1,338.4s |
| HYBRID | 1,132,393 | 970,807 | 91,441 | 70,145 | 34,663 | 16,792 | 423 | 1,072.2s |
| FULL_ALVA | 2,385,889 | 2,254,562 | 129,719 | 1,608 | 36,024 | 18,667 | 536 | 1,589.7s |

FULL_ALVA spends ~5.8x TEXT prompt tokens for +3/24 PASS (15 vs 12).

## PASS-only vs FAIL-only (mean per cell)

| arm | PASS n | prompt/PASS cell | completion/PASS cell | FAIL n | prompt/FAIL cell | completion/FAIL cell |
|---|---:|---:|---:|---:|---:|---:|
| TEXT | 12 | 8,704 | 956 | 12 | 25,522 | 2,067 |
| TEXT_VERIFY | 12 | 51,278 | 1,459 | 12 | 73,207 | 3,237 |
| HYBRID | 15 | 33,131 | 946 | 9 | 70,604 | 2,275 |
| FULL_ALVA | 15 | 68,984 | 952 | 9 | 150,125 | 2,417 |

In every arm, FAIL cells cost more than PASS cells (mechanically: more
turns/churn before termination).

## Cost per successful run (prompt tokens per verifier-PASS cell)

```text
TEXT         8,704
HYBRID      33,131
TEXT_VERIFY 51,278
FULL_ALVA   68,984
```

## Per-turn prompt (schema/interface tax context)

| arm | mean prompt/turn | schema est/turn | schema share (est) |
|---|---:|---:|---:|
| TEXT | 1,670 | 633 | ~38% |
| TEXT_VERIFY | 2,918 | 2,024 | ~69% |
| HYBRID | 2,677 | 2,715 | ~100%+ (heuristic overestimate) |
| FULL_ALVA | 4,451 | 5,693 | ~100%+ (heuristic overestimate) |

Static schema token estimates use a deterministic bytes/4 heuristic
(descriptive interface tax, not a winner metric). For the structured arms
the frozen tool schema dominates the per-turn prompt.

No currency conversion is applied (model pricing not frozen in this
record).
