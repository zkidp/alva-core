# E5 size-validation input freeze

> Date: 2026-08-30
> Status: **FROZEN INPUT / AUTHORIZATION REQUESTED / EXECUTION NOT AUTHORIZED**

## Reviewer disposition

```text
AUTHORIZATION-BINDING REVIEW : PASS
P0-12                       : CLOSED
SIZE VALIDATION             : ELIGIBLE FOR PROTOCOL-OWNER AUTHORIZATION
OPERATING CHARACTERISTICS   : NOT AUTHORIZED
CANDIDATE AUTHORING         : NOT AUTHORIZED
MODEL RUNS                  : NOT AUTHORIZED
```

This record freezes the exact input proposed for the first formal phase. It is
not an execution authorization. The committed request contains
`E5_POWER_SIMULATION_AUTHORIZATION_REQUEST` and `REQUESTED`; no active
authorization record exists in this freeze.

## Frozen execution projection

```text
phase                         = size_validation
scenario_count                = 594
unique_scenario_ids           = 594
scenario_kind                 = size only
studies_per_scenario          = 100000
calibration_draws_per_scenario= 1000000
```

Mechanical validation confirmed that every scenario has the same study count,
all IDs are unique, and no operating-characteristic scenario is present.

## SHA-256 lock

| Frozen input | SHA-256 |
|---|---|
| `POWER-SIZE-VALIDATION-CONFIG.json` | `2535637ea83947b52165c988228996064d9dd4662c73363fbc9c06212bac9151` |
| `simulation/power_simulation.py` | `912e7d92f39824a36f7bdd28f509c4549d6d1213050d944a71ca3d5ad4e23c6d` |
| `POWER-SIMULATION-SPEC.md` | `0ec4f829e0bcb4de993e00978a1e578f2a7a18cba86dd681b4273182694e4393` |
| `E5-PREREGISTRATION-DRAFT.md` | `0f4e816e9fc0df38525ce334c2f3202640be82243abe1fb2471678eff1e0c76c` |
| `simulation/ENVIRONMENT-LOCK.json` | `ed3c22d201c97a616049bd72c9f733ce3c10e788c89fdd1b2fd9f89b6e405c19` |
| `simulation/generate_authorization_request.py` | `13e80484974691089facbe6dadebff31e1d1c6c39ecdcaa998bd222a49e005d4` |
| `E5-POWER-SIZE-AUTHORIZATION-REQUEST.json` | `50362dfe28eb6baf4b4b417b60dcbf096e77d67d9091547870e302802451044a` |

## Execution boundary

The protocol owner must inspect the request and may change only:

```text
authorization: E5_POWER_SIMULATION_AUTHORIZATION_REQUEST
            -> E5_POWER_SIMULATION_AUTHORIZED

status: REQUESTED
     -> AUTHORIZED
```

All binding fields must remain byte-for-byte identical. Until that separately
identified authorization record exists, the full runner must stop before
simulation. If the eventual size record is not `PASS`, execution stops and no
operating-characteristic phase may begin.
