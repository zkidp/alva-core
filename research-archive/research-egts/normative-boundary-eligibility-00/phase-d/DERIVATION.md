# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Terminal Derivation

```text
status        : DERIVATION_COMPLETE
date          : 2026-08-24
authorization : NORMATIVE_BOUNDARY_ELIGIBILITY_00_TERMINAL_DERIVATION_AUTHORIZED
```

## Inputs (frozen)

```text
any domain with fewer than 2 eligible sources?  NO
  all 9 domains have exactly 2/2 (24 eligible, 3 NO_CANDIDATE;
  revised selection 004d834)

exactly 18 workloads frozen?  YES
  W1..W18 (PHASE-A-FREEZE-REVISED.md / 004d834)

every workload with exactly one A/B/C/D class?  YES
  A = 6  (W1, W3, W6, W7, W9, W11)
  B = 11 (W2, W4, W5, W8, W10, W12, W13, W14, W15, W16, W18)
  C = 1  (W17)
  D = 0
  6 + 11 + 1 + 0 = 18/18
```

## Frozen terminal function (PROTOCOL.md)

```text
If any domain yields fewer than 2 eligible sources:
  HOLD_ELIGIBILITY_DOMAIN_QUOTA_UNSATISFIABLE

Else if exactly 18 workloads are frozen and every workload receives
exactly one A/B/C/D classification:
  ELIGIBILITY_CROSS_SECTION_MEASURED

Else:
  HOLD_ELIGIBILITY_MEASUREMENT_INCOMPLETE
```

## Derivation

```text
domain quota    : SATISFIED (9 domains x 2 = 18)
workload freeze : SATISFIED (exactly 18 frozen)
exactly-one class : SATISFIED (18/18)

=> terminal = ELIGIBILITY_CROSS_SECTION_MEASURED
```

```text
No new semantic adjudication was performed. The derivation is mechanical
and result-independent per the frozen protocol; no new threshold or
post-hoc judgment was introduced.
```
