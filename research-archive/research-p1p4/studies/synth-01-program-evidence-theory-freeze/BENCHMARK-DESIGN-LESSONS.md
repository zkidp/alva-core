# Benchmark Design Lessons

## Baseline failure is not agent headroom

`PROGRAM_BASELINE_FAIL` does not imply
`STRONG_AGENT_BASELINE_HAS_HEADROOM`.

A program can fail a task before modification while a strong agent, given the
ordinary interface, closes every selected task. P3-05 demonstrates this
directly: B0 reached public, hidden, and regression PASS on 6/6 tasks. Therefore
the treatment arms had a correctness ceiling and cannot support an incremental
correctness claim even though automatic feedback timing differed.

P3-05 remains closed. Do not reopen it by tuning harder tasks after observing
the 6/6 B0 outcome; doing so would change the population in response to results
and turn a stopping-rule result into outcome-guided selection.

## Prospective benchmark construction

Future confirmatory work should separate two populations:

1. **Independent calibration pool**: estimate whether the intended agent/model,
   budget, and common interface leave measurable task headroom and whether the
   endpoint can vary without infrastructure failure.
2. **Untouched formal held-out pool**: freeze before calibration outcomes are
   used for execution decisions; do not tune, replace, or filter tasks according
   to treatment performance.

Calibration should be arm-blinded where feasible and should qualify the common
workflow, not select tasks because one treatment wins. Formal tasks must preserve
predeclared denominators, failure outcomes, ceilings, and stop rules.

## Endpoint and telemetry lessons

- Record program validity, change safety, and behavioral closure separately.
- Freeze safety numerators and denominators before execution. SS1's formal
  correctness/token tests passed, but its study remains HOLD because the required
  mutation-safety rate was not recoverable; SS2 has a parallel unevaluable
  unnecessary-site sentinel that does not change its primary FAIL.
- Demonstrate that information is valid, delivered, and consumed/reachable;
  none is a substitute for behavioral closure.
- Measure repeated information footprint and lifecycle calls. Cached input is
  not zero-cost evidence and call ceremony is not automatically causal burden.
- Preserve a meaningful repair window after the intervention. This is a design
  requirement motivated by observed trajectories, not proof of T4.
- Do not pool heterogeneous developmental tasks, languages, mechanisms, or
  endpoints into a single formal effect estimate.

These are methodological recommendations only. They do not authorize a new
benchmark, candidate pool, mechanism, pilot, or model call.
