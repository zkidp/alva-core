# P3 — set_effect Obligation-Level Analysis

**Label:** POST-CONFIRMATORY / EXPLORATORY.

Executed exactly the frozen protocol `P2-OBLIGATION-LEVEL-PROTOCOL.md`.

## Deltas (task-unit mean of HYBRID − TEXT pass fractions)

| Population | n | Δ_OBL001 | Δ_OBL002 | Δ_OBL003 | Δ_uncovered | Ψ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| main_scorable_excl_C001 | 39 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| sensitivity_nonfloor | 19 | 0.0 | 0.0 | None | 0.0 | 0.0 |
| sensitivity_floor_only | 20 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

Every obligation-level delta is exactly 0.0 and every permutation p = 1.0: within set_effect, HYBRID and TEXT produced identical obligation pass rates on the covered obligation (OBL-001), the uncovered obligations (OBL-002/003), and the specificity contrast Ψ. There is no treatment-specificity signal to interpret.

## OBL-002 absolute levels

| Arm | OBL-002 PASS | scored | PASS fraction |
| --- | ---: | ---: | ---: |
| TEXT | 47 | 83 | 0.5663 |
| HYBRID | 47 | 82 | 0.5732 |

Absolute OBL-002 pass rates are nearly identical across arms (TEXT 56.6%, HYBRID 57.3%; session-level). A non-significant arm comparison is not evidence of equality; the estimate and uncertainty are reported above as exact zero deltas with p = 1.0.

## Non-discriminative sessions / tasks

- Sessions that fail end-to-end but carry obligation-level information (≥1 PASS and ≥1 FAIL predicate): **71** (identities in the JSON/CSV).
- Tasks that are binary-tied end-to-end yet become discriminative at obligation level: **0** (none). The floor tasks' obligation patterns are identical across arms, so obligation-level scoring does not recover task-level discrimination beyond binary scoring.

## Adopted-but-failing bottleneck (descriptive)

- HYBRID adopted-but-failing sessions: 34 fail OBL-002 only; 2 have no predicate signal (C001 verifier runtime errors).
- TEXT failing sessions: 36 fail OBL-002 only; 37 fail project check with no predicate signal.
The descriptive bottleneck claim is supported: when an adopted set_effect session still fails the full task, the failure is concentrated on OBL-002 (constructor/state-entry), and the same OBL-002 bottleneck appears in the TEXT arm.

## C001 sensitivity

C001 is excluded from obligation deltas (all TEXT/HYBRID sessions unscorable due to the verifier defect). C001 is also a TV32 member (3 unscorable TV sessions; D0.1 reporting applies).
