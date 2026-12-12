# Independent Calibration Protocol

## Purpose and separation

The calibration pool qualifies task-template families, estimates design
parameters, and supports prospective threshold/sample-size selection. It does
not contribute a task, session, estimate, p-value, or denominator to the formal
analysis.

Calibration and formal pools must use disjoint template-instance identifiers,
generator namespaces, seeds, source-tree hashes, task bytes, verifier bytes,
hidden-acceptance bytes, references, mutants, and regression suites. Formal
generation is technically disabled until the calibration, threshold, power,
and generation-rule freezes are complete.

## Frozen-before-calibration inputs

Before any calibration request, freeze:

- model/provider/reasoning and all budgets;
- common system prompt, task envelope, tools, and response policy;
- source language/compiler and execution environment;
- the three arm schemas and support generators;
- template families and calibration-only generation namespace;
- run count per template, arm/order schedule, retry and infrastructure rules;
- event schema and metric code;
- the candidate threshold grid below; and
- a declaration that no calibration item may become formal.

Support content and timing cannot be tuned from calibration outcomes. A concrete
implementation defect requires an additive amendment and a wholly fresh
calibration pool; the defective pool remains non-operative evidence.

## Measurements

Run the strong-baseline `CTRL` schedule needed to estimate baseline success,
construction closure, behavioral-open frequency, first support eligibility,
and remaining generation headroom. The host may compute both support payloads
in shadow mode from permitted public surfaces but must not deliver them to CTRL.

Run the complete prescheduled three-arm calibration schedule to estimate the
paired outcome cells required for power. Those treatment outcomes may influence
formal sample size only; they may not change support content, template semantics,
alignment labels, or formal tasks.

Report every template, including rejected templates, with exact numerators,
denominators, confidence intervals, eligibility ordinals, headroom, delivery,
and infrastructure failures.

## Candidate admission thresholds

Numeric thresholds are not selected in CONF-00. The following prospective
candidate set is frozen so calibration cannot invent a favorable cut point:

| Dimension | Candidate values | Scientific/measurement anchor |
| --- | --- | --- |
| Minimum successes and failures under CTRL | `3`, `4`, `5` of each | Ensures direct evidence of both outcomes; higher values reduce ceiling/floor risk but reject more templates. |
| Dominant open-state share among CTRL failures | `0.60`, `2/3`, `0.75` | Ranges from clear majority to strong concentration; higher values improve construct purity and reduce yield. |
| Competing open-state maximum among CTRL failures | `0.25`, `0.20`, `0.10` | Bounds mixed bottlenecks; lower values improve separation and reduce yield. |
| Eligible-run share for aligned support | `0.60`, `2/3`, `0.75` | Requires the treatment to be deliverable on most relevant trajectories. |
| Minimum median remaining headroom | `0.25`, `1/3`, `0.50` | Represents a quarter, one of three broad workflow phases, or half of both request/token budget remaining. |

The run count per template determines the exact attainable count versions of
these proportions and is frozen with the power design before calibration.

## Selection rule after calibration

Threshold selection is a protocol-owner decision made without formal tasks and
recorded with two independent components:

1. **Scientific utility:** choose the strictest candidate definition judged to
   represent a dominant active bottleneck and usable repair window, with a
   written justification that does not cite projected statistical power.
2. **Feasibility check:** use the frozen power procedure to determine whether
   that definition can supply the required balanced held-out population. If it
   cannot, stop or increase independently generated formal capacity; do not
   weaken the scientific definition merely to cross 80% power.

All candidate threshold combinations, template yields, projected sample sizes,
and sensitivity results are published. The chosen thresholds and rejected
alternatives are hash-frozen before formal held-out generation.

## Current gate

`CALIBRATION_EXECUTION = NOT_AUTHORIZED`. This document contains no calibration
result and authorizes no provider request.
