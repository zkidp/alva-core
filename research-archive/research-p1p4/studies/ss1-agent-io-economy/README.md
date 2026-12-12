# SS1 — Agent I/O Economy

SS1 is a new, design-only study of whether the compact Substrate V1 agent
interface reduces model-visible interaction burden without materially reducing
correctness. It is not an E4/E5 rerun and does not treat implementation byte
benchmarks as agent-level evidence.

## Frozen design baseline

- implementation repository: `zkidp/alva-core`
- product branch: `codex/core-substrate-v1`
- implementation tip: `df703000f353addf4f680482fec50829f48c34a9`
- historical E4/E5 role: design priors and failure-mode lessons only
- current lifecycle: `DESIGN_ONLY`
- model calls: `NOT_AUTHORIZED`

## Package map

The package separates the research question, arm contract, task population,
estimands, telemetry, simulation, preregistration, admission gates, budget,
mechanical validation, and decision. `derived/` contains deterministic outputs
from the simulation; it contains no observed model outcome. The reproducibility
record captures an independent Linux replay of the committed design bytes.
`SS1-REVIEWER-RESPONSE-01.md` records the six-item narrow revision after the
first reviewer verdict; its replacement replay is recorded separately rather
than overwriting the earlier reproduction record.

## Reproduce

From this directory:

```bash
python SS1-POWER-SIMULATION.py --output-dir derived
python validate_ss1_design.py --study-dir . --output SS1-DESIGN-VALIDATOR.json
```

The design package does not authorize task authoring, calibration, scheduling,
or execution. Those require the decision and admission sequence stated in the
preregistration and gate documents.
