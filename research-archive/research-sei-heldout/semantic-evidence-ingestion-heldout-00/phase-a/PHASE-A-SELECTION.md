# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Phase A Selection (Status)

> Status: **HOLD_HELD_OUT_PHASE_A_POOL_OUT_OF_BOUNDS**

## Frozen selection function (stated, NOT applied)

```text
1. retain only candidates satisfying all frozen eligibility/exclusion rules;
2. satisfy >=3 domains;
3. satisfy max 2 workloads/domain;
4. order remaining candidates by the FIXED source-enumeration order;
5. scan in that order and take the earliest candidate whose inclusion does
   not make the final >=3-domain / max-2-per-domain constraints impossible;
6. continue until exactly 6.
```

## Why selection was NOT performed

```text
frozen rule (WORKLOAD-SELECTION.md):
  candidate pool MUST contain 8-10 eligible tasks before selection.

actual mechanical pool:
  12 eligible candidates (all 12 frozen sources yielded a candidate).

12 > 10 => the frozen pool bound is violated.

Frozen consequence:
  STOP with a protocol-visible HOLD (pool outside frozen bounds);
  no discretionary adjustment.
```

No candidate was added, removed, or re-ranked to force the pool into
bounds. No selection of exactly 6 was made.

## Frozen pool facts

```text
eligible candidates : 12  (C01..C12, source order)
domains present     : serialization/parsing(2), validation(2),
                      security/privacy(1), date-time(1),
                      data-structure/algorithm(1), build/tooling(2),
                      configuration(1), API/error semantics(1), other(1)
captured before selection : 12/12
semantic contents used for selection : NO
```

## Next step (protocol owner)

```text
decide between:
(a) accept the HOLD as terminal for this acquisition configuration; or
(b) a frozen pre-outcome amendment (e.g., reduce the source list or add a
    frozen secondary eligibility screen) — a NEW design/evidence cycle,
    not an in-packet interface/selection adjustment.
```
