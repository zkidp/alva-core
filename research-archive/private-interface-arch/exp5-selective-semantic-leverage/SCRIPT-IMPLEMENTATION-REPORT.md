# E5 power-simulation script implementation report

> Date: 2026-08-30  
> Status: **P0-12 REVIEW PASS / FINAL SIZE INPUT FROZEN / PROTOCOL-OWNER AUTHORIZATION REQUESTED**
> Normative inputs: E5 Preregistration Revision 6 and Power Specification
> Revision 4.

## Implemented surface

- exact task-level sign-flip p-values using integer dynamic programming;
- batch deduplication by the sufficient `(n_abs1,n_abs2,n_abs3,observed_sum)`
  signature;
- probability-scale baseline calibration;
- explicit effect-group calibration for family and within-family weak-null
  groups;
- exact-zero inactive-group calibration;
- explicit `INFEASIBLE` probability-support terminals;
- distributed, two-family, set-effect-only, neutral, sharp-null, and
  heterogeneous weak-null scenario support;
- beta-binomial replicate ICC sensitivity;
- breadth, H1, and neutral-safety operating characteristics;
- Wilson intervals and weak-null size fail-stop records;
- deterministic per-scenario `PCG64DXSM` seeding;
- serial/parallel result equivalence;
- complete size-validation and operating-characteristic config generation; and
- fail-closed, content-bound full-mode authorization;
- exact Python/NumPy/platform environment locking;
- per-row linkage to run-level integrity metadata;
- size PASS records binding exact config and result bytes; and
- historical size-input verification before operating-characteristic runs.

Full execution is split into two future phases:

```text
size_validation
  -> PRIMARY-TEST-SIZE-VALIDATION.json PASS bound to exact script/config/results/
     specifications/environment/scenario count/studies/calibration bytes
  -> operating_characteristics
```

The second phase cannot start with a missing, failed, or byte-mismatched size
record, config, or result set.

## Static and unit validation

```text
Python compile                         PASS
unittest                              27/27 PASS
DP vs brute force, counts 1..20       PASS
DP vs independent convolution, 21/30/72 PASS
batch vs scalar exact p-values        PASS
baseline calibration                  PASS
positive/negative/zero group calibration PASS
infeasible support diagnostic         PASS
beta-binomial ICC count variance      PASS
serial/parallel reproducibility       PASS
full-mode missing/invalid auth HOLD   PASS
all ten authorization binding fields enforced PASS
locked environment equals live runtime PASS
formal config without authorization creates no output PASS
grid completeness and unique IDs      PASS
odd N=15 weak-null zero-extra rule    PASS
```

Implementation hashes at this checkpoint:

| File | SHA-256 |
|---|---|
| `power_simulation.py` | `912e7d92f39824a36f7bdd28f509c4549d6d1213050d944a71ca3d5ad4e23c6d` |
| `generate_configs.py` | `e0ac06977e76c647557b4979a5d5859e25ed2031bc8689af814e1338d3f5a3ad` |
| `generate_authorization_request.py` | `13e80484974691089facbe6dadebff31e1d1c6c39ecdcaa998bd222a49e005d4` |
| `ENVIRONMENT-LOCK.json` | `ed3c22d201c97a616049bd72c9f733ce3c10e788c89fdd1b2fd9f89b6e405c19` |
| `test_power_simulation.py` | `b9c2b74f376c7344a6478359378f8c4b2cb99a614240117bf37a5f7882813327` |
| `test_generate_configs.py` | `d7efa1ff191f9970e9c480191d970df7a52fedc41358f9d5ce46ecfa2860b79d` |

## Reduced synthetic smoke

The authorized engineering-only smoke used:

```text
5 synthetic scenarios
200 studies/scenario
20,000 calibration draws/scenario
workers = 2
```

All five required artifacts were produced. Integrity reported:

```text
engineering_only = true
all_terminal = true
scenario_count = 5
script_sha256 = 912e7d92f39824a36f7bdd28f509c4549d6d1213050d944a71ca3d5ad4e23c6d
```

Parallel and serial `POWER-SIMULATION-RESULTS.json` were byte-identical:

```text
sha256 = 36a4ffddba76330b4df541179594464d2fa7b145187e9932276a6a05edc97bcb
```

Smoke estimates are engineering observations only. They do not select N and
must not appear as E5 scientific evidence.

## Final size input and draft operating grid

The generator produced, without executing either grid:

```text
size-validation scenarios            = 594
operating-characteristic scenarios   = 1224
```

The size-validation config is now the frozen proposed execution input:

```text
POWER-SIZE-VALIDATION-CONFIG.json
  2535637ea83947b52165c988228996064d9dd4662c73363fbc9c06212bac9151

E5-POWER-SIZE-AUTHORIZATION-REQUEST.json
  50362dfe28eb6baf4b4b417b60dcbf096e77d67d9091547870e302802451044a

POWER-OPERATING-CHARACTERISTICS-CONFIG.json
  80c2e73153f957df1da323c61f959cabd5dd3a40e4fa2a415ffc21fcc30bbaf4
```

Only the size config and its `REQUESTED` authorization record are committed.
The operating config remains an uncommitted implementation-review projection.
Neither was used to run a full scenario.

## Current gate

```text
script implementation              : COMPLETE
unit/static engineering validation : PASS
reduced synthetic smoke            : PASS
independent script review          : PASS
P0-12 content-bound authorization  : CLOSED / REVIEW PASS
final size input                   : FROZEN
size authorization request         : REQUESTED / NOT AUTHORIZED
full size-validation simulation    : NOT AUTHORIZED
operating-characteristic simulation: NOT AUTHORIZED
candidate authoring                : NOT AUTHORIZED
model calls                        : NOT AUTHORIZED
```

The next permissible action is a narrow execution-binding check of the frozen
config, environment lock, and `REQUESTED` record. No 594-scenario
size-validation run may begin from this report alone. P0-13 deterministic
design selection and the selected-design 100,000-study confirmation remain
deferred until after the size phase is authorized and completed.
