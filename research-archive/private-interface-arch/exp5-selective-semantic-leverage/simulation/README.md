# E5 power simulator

Status: implementation under script review. Full power simulation is not
authorized.

The implementation follows `../POWER-SIMULATION-SPEC.md` Revision 4.

## Allowed engineering checks

```powershell
python -m unittest -v test_power_simulation.py
python power_simulation.py `
  --mode smoke `
  --workers 2 `
  --smoke-studies 200 `
  --smoke-calibration-size 20000 `
  --output-dir smoke-output
```

Smoke output is marked `engineering_only=true`. It cannot be used to select an
E5 task count or support a scientific result.

## Full-mode gate

First generate a review request from the exact formal config bytes:

```powershell
python generate_authorization_request.py `
  --config POWER-SIZE-VALIDATION-CONFIG.json `
  --output E5-POWER-SIZE-AUTHORIZATION-REQUEST.json
```

The helper emits `REQUESTED`, never `AUTHORIZED`. `--mode full` fails closed
unless `--authorization-record` names a protocol-owner record containing the
active tokens and the exact generated binding:

```json
{
  "authorization": "E5_POWER_SIMULATION_AUTHORIZED",
  "status": "AUTHORIZED",
  "phase": "size_validation",
  "script_sha256": "...",
  "config_sha256": "...",
  "power_spec_sha256": "...",
  "preregistration_sha256": "...",
  "environment_lock_sha256": "...",
  "expected_scenario_count": 594,
  "expected_studies_per_scenario": 100000,
  "expected_calibration_size": 1000000,
  "environment": {"...": "exact locked values"}
}
```

No such authorization record is part of the current repository state. Adding
or fabricating one is outside implementation authorization. Full execution must
wait for static review, unit tests, DP/brute-force validation, calibration and
weak-null tests, serial/parallel reproducibility, reduced smoke, and an explicit
protocol-owner authorization. Any changed byte, scale field, or live runtime
causes `HOLD_E5_POWER_AUTHORIZATION_BINDING_MISMATCH` before simulation.

Full execution is also phase-gated. A `size_validation` configuration may
contain only size scenarios. An `operating_characteristics` configuration
requires `--size-validation-record`, `--size-validation-config`, and
`--size-validation-results`. The runner verifies the PASS record against exact
historical config/result hashes, scenario sequence, study/calibration scale,
normative documents, script, and environment lock. This prevents power search
from continuing after an inflated or byte-mismatched weak-null test-size run.

## Required script-review evidence

- exact sign-flip DP matches brute force for nonzero counts 1–20;
- large-count DP matches an independent convolution implementation;
- zero-target effect groups calibrate to zero on the probability scale;
- positive and negative within-family groups calibrate separately;
- infeasible targets expose their attainable range;
- beta-binomial count variance matches the frozen ICC construction;
- serial and parallel smoke results are byte-equivalent after serialization;
- missing or invalid full authorization fails closed; and
- all five required output artifacts are generated.
