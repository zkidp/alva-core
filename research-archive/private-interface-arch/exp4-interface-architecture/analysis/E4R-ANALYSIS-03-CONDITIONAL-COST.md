# E4R layer 3 — conditional cost (same frozen metric derivations as E4)

## All runs (8 cells per arm)

| arm | prompt | cached | cache_write | uncached-rest | completion | reasoning | turns | wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TEXT | 285,493 | 245,549 | 21,813 | 18,131 | 15,003 | 6,472 | 110 | 339.2s |
| TEXT_VERIFY | 456,640 | 392,485 | 35,441 | 28,714 | 18,014 | 8,146 | 167 | 435.9s |
| HYBRID | 513,810 | 453,150 | 38,226 | 22,434 | 14,326 | 7,005 | 166 | 444.8s |
| FULL_ALVA | 1,155,336 | 1,091,648 | 63,028 | 660 | 16,724 | 8,398 | 220 | 624.1s |

## PASS-only vs FAIL-only (mean per cell)

| arm | PASS n | prompt/PASS cell | completion/PASS cell | FAIL n | prompt/FAIL cell | completion/FAIL cell |
|---|---:|---:|---:|---:|---:|---:|
| TEXT | 4 | 8,136 | 998 | 4 | 63,237 | 2,753 |
| TEXT_VERIFY | 4 | 45,391 | 1,901 | 4 | 68,769 | 2,603 |
| HYBRID | 4 | 27,007 | 960 | 4 | 101,446 | 2,622 |
| FULL_ALVA | 3 | 61,944 | 795 | 5 | 193,901 | 2,868 |

In every arm, FAIL cells cost far more than PASS cells (step-capped churn).

## Cost per successful run (prompt tokens per PASS cell)

```text
TEXT         8,136
HYBRID      27,007
TEXT_VERIFY 45,391
FULL_ALVA   61,944
```

## Per-turn prompt (schema/interface tax context)

| arm | mean prompt/turn | schema est/turn |
|---|---:|---:|
| TEXT | 2,595 | 633 |
| TEXT_VERIFY | 2,734 | 2,024 |
| HYBRID | 3,095 | 2,715 |
| FULL_ALVA | 5,252 | 5,693 |

No currency conversion (pricing not frozen). Descriptive only.
