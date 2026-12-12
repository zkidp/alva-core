# P0-22 sensitivity-layer design (Amendment-01)

> Date: 2026-08-31
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Depends on: POWER-SIMULATION-SPEC.md Section 9; E5-TASK-COUNT-FREEZE-AM01
> (applicable 120, neutral 48)

## 1. Purpose

The selected task count (120 applicable + 48 neutral) is evaluated under the
Section-9 sensitivity scenarios. Sensitivity **does not** re-select N, cannot
replace the core design rule, and cannot post hoc change 120/48. It exists to
disclose fragility for the final independent review.

## 2. Frozen execution inputs

```text
applicable per family = 40 (120 total)
neutral              = 48
replicates           = 3
arms                 = TEXT, HYBRID
calibration          = 1,000,000
studies per scenario = 20,000
```

Sensitivity uses the same `power_simulation.py` (`912e7d92...`) with
`run_scenario(..., family_offset_rotation=...)`; no simulator modification.

## 3. Scenario layers (all at selected N = 40/family applicable, 48 neutral)

### 3.1 High-heterogeneity grid

Same structure as the core OC grid but heterogeneity = `high`:

```text
applicable: baseline {0.40, 0.60, 0.80} x pattern
            {distributed, two-family x3, set-only}
            x delta {0.10, 0.15, 0.20, 0.25}
            = 3 x 5 x 4 = 60 scenarios

neutral:    baseline {0.40, 0.60, 0.80}
            x delta {0.00, -0.05, -0.10, -0.15}
            = 12 scenarios
```

### 3.2 Rotated family baseline offsets

Centered offset vector `(-0.35, 0, +0.35)` rotated across the three family
labels (rotations 0, 1, 2), at baseline {0.60, 0.80} (ceiling-proximate),
distributed and two-family patterns, delta {0.15, 0.20}:

```text
applicable: 2 baselines x 4 patterns x 2 deltas x 3 rotations = 48
```

### 3.3 Beta-binomial ICC overdispersion

ICC targets `rho = {0.05, 0.15}` using the frozen kappa construction, at
baseline {0.40, 0.60, 0.80}, low and e4_like heterogeneity, distributed
pattern, delta {0.15, 0.20}:

```text
applicable: 3 baselines x 2 het x 2 deltas x 2 rho = 24
```

### 3.4 One-family true harm near -0.10

One family carries true marginal harm `-0.10`, the other two carry balanced
positive targets preserving overall delta +0.15:

```text
applicable: baseline {0.40, 0.60, 0.80} x harmed-family {3 rotations}
            x heterogeneity {low, e4_like}
            = 18
```

### 3.5 Asymmetric family effects (same overall delta)

Asymmetric positive targets preserving overall delta +0.15:
`(+0.05, +0.20, +0.20)`, rotated across families; baseline
{0.40, 0.60, 0.80}, heterogeneity {low, e4_like}:

```text
applicable: 3 baselines x 3 rotations x 2 het = 18
```

### 3.6 Calibration-near-ceiling at baseline 0.80

Distributed and two-family at baseline 0.80, delta {0.15, 0.20, 0.25},
heterogeneity {low, e4_like, high}:

```text
applicable: 4 patterns x 3 deltas x 3 het = 36
```

## 4. Scenario count

```text
applicable = 60 + 48 + 24 + 18 + 18 + 36 = 204
neutral    = 12
TOTAL      = 216 scenarios
```

## 5. Execution

`run_sensitivity_am01.py` reads `SENSITIVITY-CONFIG-AM01.json`, runs each
scenario with the frozen simulator's `run_scenario` (rotation where specified),
and writes the same result/binding artifacts as OC runs. It requires the R2
size record and AM01 task-count freeze as binding inputs.

## 6. Stop boundaries

```text
formal sensitivity execution : NOT AUTHORIZED (requires REQUESTED -> AUTHORIZED)
candidate authoring          : NOT AUTHORIZED
model calls                  : NOT AUTHORIZED
```

Sensitivity outcome cannot alter the frozen N=120/48.
