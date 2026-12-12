# MIGRATION-REPORT — unblinded stage reconstruction (Session C1)

> Date: 2026-08-22. Inputs: frozen BLIND-CODING (Session A, 136/136 cases,
> labels frozen before unblinding) + sealed UNBLIND-KEY (opened only after
> both sessions froze). Descriptive reconstruction only.

## 1. Unblinding control

```text
key SHA-256: 6A3F1AE68015279E5595CE0340FE518C7D7854BDF5DDCD9248CAD2008E86126A
opened after: SESSION_A_FROZEN = true, SESSION_B_FROZEN = true
```

## 2. Stage-level label distributions (all runs)

| label | FORMAL-72 (n=72) | CONFIRMATORY-01 (n=64) |
|---|---:|---:|
| PASS | 16 | 42 |
| G3_constructability | 1 | 0 |
| G5_capability_discovery | 1 | 0 |
| G6G7 (subclass unclear) | 6 | 0 |
| G6a_local_semantic | 3 | 1 |
| G6b_consumer_wiring | 0 | 5 |
| G6c_dispatch_integration | 13 | 0 |
| G6d_validation_boundary | 10 | 4 |
| G7_completeness | 2 | 4 |
| G8G9_timeout_build | 4 | 2 |
| G9_timeout | 16 | 6 |

## 3. Residual profile among FAILED runs

| metric | FORMAL-72 (56 failed) | CONFIRMATORY-01 (22 failed) |
|---|---:|---:|
| G6G7 family share | 60.7% | 63.6% |
| discovery/structural share | 3.6% | 0.0% |
| timeout share | 35.7% | 36.4% |
| PASS share (all runs) | 22.2% | 65.6% |

G6G7 family = G6a + G6b + G6c + G6d + G6G7 + G7.

## 4. Verdict

```text
HISTORICAL MIGRATION HYPOTHESIS = NOT_SUPPORTED
```

The dominant residual class among failed runs is the G6G7 (semantic
integration / post-mutation) family in **both** stages (60.7% vs 63.6%),
and the timeout share is essentially unchanged (35.7% vs 36.4%).
Discovery/structural classes were never dominant (3.6% vs 0.0%). The
hypothesis that the dominant residual failure profile shifted toward
semantic integration is therefore **not observed** in blind recoding.

What is observed is a large reduction in failure rate: PASS share rose from
22.2% (FORMAL-72) to 65.6% (CONFIRMATORY-01), with the residual profile among
the remaining failures being compositionally similar. This is descriptive
only; no causal migration is claimed.

## 5. Independence from SPEC-WEIGHT-00

This verdict is independent of the SPEC-WEIGHT-00 implementation gate (see
`SPEC-WEIGHT-00/DECISION.md`). The two-dimensional combination is interpreted
in that document.
