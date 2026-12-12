# OC status-count correction (P0-19)

> Date: 2026-08-31
> Status: **RECONCILIATION RECORD**
> Corrects: commit `1eff5d1` commit message reporting `1223 OK + 1 INFEASIBLE`

## 1. What is corrected

The commit message for `1eff5d1` stated:

```text
all_terminal 1224 (1223 OK, 1 INFEASIBLE)
```

That count is **incorrect**. The authoritative mechanical
`Counter(status)` over the committed
`OPERATING-CHARACTERISTICS-OUTPUT/POWER-SIMULATION-RESULTS.json` is:

```text
OK           = 900
INFEASIBLE   = 324
TOTAL        = 1224
```

The earlier `1223 + 1` figure was a reporting error only. It did not change
any artifact bytes, any selector decision, or the HOLD outcome.

## 2. Why 324 INFEASIBLE is expected, not anomalous

The frozen DGP targets are mathematically unattainable in a subset of cells:

```text
two-family active family target = 1.5 x D
set-only set_effect target      = 3 x D
```

At baseline .80, the maximum positive probability-scale marginal delta is
about `1 - .80 = .20`, so targets such as `+.225`, `+.300`, and `+.450`
cannot be realized. POWER-SIMULATION-SPEC.md explicitly anticipates these
cells and requires them to be retained and reported as `INFEASIBLE` rather
than clipped or dropped.

Mechanical breakdown of the 324 INFEASIBLE rows by pattern:

```text
set-only      = 144
two-family    = 162
distributed   =  18
neutral       =   0
```

The 18 INFEASIBLE distributed rows correspond to ceiling-proximate
distributed targets (e.g. baseline .80 with the largest true delta) whose
calibration also exceeds attainable probability support; these are reported
and handled by the P0-15 feasible-denominator semantics in the selector.

## 3. No effect on prior records

```text
1224 OC computational execution   : PASS (unchanged)
run_binding_id = f479aabb...
script_sha256  = 912e7d92...

Grid-01 selector result           : VALID HOLD (unchanged)
applicable provisional_n          : none
neutral provisional_n             : none
```

No artifact was modified to produce this record. `1eff5d1` remains the
unchanged execution commit; this file is an additive reconciliation record.
