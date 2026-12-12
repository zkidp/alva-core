# E4R layer 6 — A11 concordance-corrected sensitivity (POST-HOC)

> Designation: **post-hoc concordance-corrected sensitivity analysis**
> (TASK-CONCORDANCE-REPAIR-02 / A11-EVAL-REPAIR-01). NOT confirmatory.
> Model outputs, trajectories, and statement are unchanged; only the
> verifier predicate that exceeded the statement was corrected.

## Result (replay-derived, frozen)

| A11 arm | raw E4R | corrected sensitivity |
|---|---:|---:|
| TEXT | 0/2 | **2/2** |
| TEXT_VERIFY | 0/2 | **2/2** |
| HYBRID | 0/2 | **2/2** |
| FULL_ALVA | 0/2 | 0/2 (no committed state) |
| total | 0/8 | **6/8** |

Sanity: canonical reference PASS; wrong variants w1/w2 FAIL under the
corrected semantics.

## Corrected composite sensitivity view (96 runs)

| arm | E4 non-defective (64) | E4R A03+A06+A08 (24) | A11 corrected (8) | composite sensitivity |
|---|---:|---:|---:|---:|
| TEXT | 12/16 | 4/6 | 2/2 | **18/24 = 75.0%** |
| TEXT_VERIFY | 12/16 | 4/6 | 2/2 | **18/24 = 75.0%** |
| HYBRID | 15/16 | 4/6 | 2/2 | **21/24 = 87.5%** |
| FULL_ALVA | 15/16 | 3/6 | 0/2 | **18/24 = 75.0%** |

This matches the pre-registered decision-support projection only after
mechanical replay; it remains a post-hoc sensitivity view.
