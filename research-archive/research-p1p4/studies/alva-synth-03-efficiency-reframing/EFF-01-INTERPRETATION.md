# EFF-01 interpretation freeze

## Primary result

`ALVA_EFF_01_NO_DEVELOPMENTAL_UTILITY_SIGNAL`

- S0 `FINAL_CORRECT`: 4/24.
- S1 `FINAL_CORRECT`: 6/24.
- Difference: +0.0833333333.
- Baseline-fail/treatment-pass: 2.
- Baseline-pass/treatment-fail: 0.
- Net rescue: +2.

The prospectively frozen developmental utility gate failed. The direction is descriptive only. EFF-01 does not establish that `CHANGE_SIGNATURE`, mechanical offload, or ALVA improves correctness, and it does not imply that a larger sample would validate the direction.

## Secondary mechanism result

`ALVA_EFF_01_BUDGET_TRANSFER_PATHWAY_OBSERVED`

| Endpoint | S0 | S1 |
|---|---:|---:|
| Median stable mechanical-closure request | 18 | 12 |
| Median requests remaining after closure | 5 | 10.5 |
| Median mechanical-edit requests | 5.5 | 1 |
| Semantic closure count | 4 | 6 |

All prospectively frozen A-E pathway conditions passed. This supports a developmental mechanism account: the constrained operation moved deterministic propagation work out of the model-mediated loop, reached mechanical closure earlier, and left more finite interaction headroom. It did not reliably transfer that headroom into full task correctness.

No treatment safety regression was observed under the frozen criteria.

## Cost observations

Relative change is `(S1 - S0) / S0`; negative values indicate lower S1 consumption.

| Metric | S0 | S1 | Absolute change | Relative change |
|---|---:|---:|---:|---:|
| Provider requests | 547 | 540 | -7 | -1.2797074954% |
| Total tokens | 1,878,748 | 1,790,488 | -88,260 | -4.6978093922% |
| Median tokens/task | 82,884.5 | 75,260 | -7,624.5 | -9.1989455206% |
| Output tokens | 93,230 | 71,137 | -22,093 | -23.6973077336% |
| Wall seconds | 1,987.9822245000396 | 1,799.257492899953 | -188.72473160008667 | -9.4932806377% |

These are developmental descriptive observations, not confirmatory efficiency estimates. Cached input remains part of provider-reported input and total accounting.

## Frozen interpretation

The efficiency-first candidate is evidence-supported at the design level:

> On cross-entity signature-evolution tasks, constrained mechanical propagation reduced model-mediated mechanical editing burden and reached mechanical closure earlier, without observed safety regression.

Current evidence level: `MECHANISM_OBSERVED`, with provider/token cost direction `DIRECTIONAL_ONLY`. The claim is not confirmatory and is bounded to the frozen model, generated task population, operator, and host environment.
