# CONF-01 — Calibration Readiness and Statistical Engine Freeze

## Final state

`CONF_01_CALIBRATION_READINESS_FROZEN_PASS`

- Research start: `b6da3be7f053314b1fd3a21e6f46791e76432eee`
- CONF-00: `CONF_00_DESIGN_FROZEN_PASS / UNCHANGED`
- T4: `THEORY_CANDIDATE / UNCHANGED`
- Model generation calls: `0`
- Input-token calls: `0`
- Calibration model runs: `0 / NOT_AUTHORIZED`
- Formal tasks generated: `0 / NOT_AUTHORIZED`
- Formal study runs: `0 / NOT_AUTHORIZED`

CONF-01 freezes the executable support/common-path implementation,
calibration-only task generator and 480-slot schedule, host-observable event
instrumentation, exact primary-test engine, and future power/sensitivity
machinery. Calibration packages were generated and structurally qualified with
zero model calls; their hidden material is represented publicly only by hashes
and an aggregate private-manifest commitment.

## Frozen calibration resolution

There are eight calibration-only templates, four intended for each prospective
bottleneck family. Each template has 20 prescheduled replicates per arm. Twenty
runs distinguish whole-run minimum thresholds of 0.60, 2/3, and 0.75 as 12,
14, and 15; competing maxima of 0.25, 0.20, and 0.10 as 5, 4, and 2; and permits
the frozen minimum success/failure counts 3, 4, and 5 without outcome use.
Failure-denominator mappings for every denominator 1–20 are frozen separately.

## Boundaries retained

CONF-00 bottleneck definitions, alignment, estimand, candidate threshold grid,
candidate `delta_I` set `{0.10, 0.15, 0.20}`, falsifier, and no-rescue rule were
not modified. `DELTA_I` and formal `n_C/n_B` remain `NOT_FINAL`.

No calibration call is authorized by this PASS. The next action requires a
separate calibration-execution authorization bound to these exact bytes.
