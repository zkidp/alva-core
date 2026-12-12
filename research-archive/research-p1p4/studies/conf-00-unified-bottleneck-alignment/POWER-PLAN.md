# Prospective Power and Inference Plan

## What is and is not frozen here

CONF-00 freezes the task-paired estimand, candidate scientific effect anchors,
calibration inputs, test family, size-validation requirement, and sample-size
selection rule. It does not run power, choose `delta_I`, or choose `n_C/n_B`.

No formal outcome may enter power design.

## Meaningful-effect candidates

The candidate interaction boundaries are `0.10`, `0.15`, and `0.20` on the
task-correctness risk-difference scale. Their decision anchors are respectively
an alignment-dependent reversal equivalent to one task in ten, roughly one in
seven, or one in five. These are sensitivity candidates, not interchangeable
power knobs.

Before viewing a power result, the protocol owner must select and justify the
smallest boundary that would materially change the theory/publication decision.
Power then determines task count. If the selected boundary is infeasible under
the resource ceiling, the study holds or resources increase; the boundary is
not enlarged to manufacture power.

## Task-paired data structure

For each task define `d_t = Y_CONST - Y_BEHAV`. With one run per arm,
`d_t ∈ {-1, 0, 1}`. The complete task is retained, including ties. `D_C` and
`D_B` are means of these task-level differences and the interaction is their
difference. Arm sessions and any within-task replicates are not independent
units.

The power freeze will prefer balanced `n_C = n_B`. Any imbalance must be fixed
prospectively from generator capacity, not observed outcomes.

## Primary test

Use a one-sided exact-unconditional test on the two independent trinomial
task-difference samples. For each stratum, the sampling distribution is defined
by probabilities for `d=-1,0,1`. The test statistic is the observed difference
of stratum means.

For candidate boundary `delta_I`, compute the p-value as the supremum tail
probability over all nuisance trinomial probabilities satisfying
`E[d|C] - E[d|B] <= delta_I`. Enumerate the finite count support exactly; use a
deterministic bounded optimizer over the null nuisance space, with interval or
independent dense-bound verification showing the reported supremum is not
anti-conservative. Reject only when `p <= 0.05`. Invert the same test to report
a one-sided 95% lower confidence bound for `INTERACTION`.

Before calibration is authorized, the analysis implementation must be frozen
and validated against exhaustive small-`n` enumeration and adversarial null
boundaries. If exact nuisance maximization cannot be demonstrated, the design
must hold for an additive statistical amendment; it may not silently substitute
a session-level, asymptotic, or unpaired test.

## Calibration-derived assumptions

For every admitted candidate threshold combination, calibration supplies:

- paired CONST/BEHAV outcome-cell counts by prospective stratum;
- CTRL success and construction/behavioral-open rates;
- treatment delivery/eligibility and headroom distributions;
- between-template heterogeneity; and
- infrastructure-invalid rate.

Power scenarios use only these calibration data. For the primary paired cells,
report the plug-in estimate plus pessimistic uncertainty scenarios obtained
from simultaneous lower/upper confidence bounds and leave-one-template-family-
out fits. Do not borrow SS1/SS2/SS3, CL, P3, or formal outcomes as effect priors.

## Sample-size determination

For the independently selected `delta_I`, evaluate balanced task counts on a
pre-frozen increasing grid. At every candidate count:

1. confirm worst-case Type-I rejection is at most `0.05` over the null boundary
   and all prespecified null nuisance grids;
2. estimate power with at least the pre-frozen Monte Carlo precision under the
   calibration plug-in and all pessimistic sensitivity scenarios;
3. require power `>= 0.80` in every primary scenario;
4. require enough qualified held-out generator capacity in both strata after a
   prospective attrition reserve; and
5. report calls and cost but never optimize the design from formal outcomes.

Select the smallest balanced count satisfying all five. Freeze the exact count,
replicate count, randomization schedule, simulation code/config/environment,
random seed, null-size results, power results, and raw hashes before formal task
generation. If none satisfies the criteria under the predeclared absolute call
ceiling, return `HOLD_CONF_POWER_OR_CAPACITY_UNSATISFIABLE`.

## Sensitivity consequences to report

The power report must cross-tabulate every candidate admission threshold and
effect boundary with:

- calibration template yield and stratum balance;
- paired discordance and estimated interaction;
- required `n_C/n_B`;
- projected three-arm call count;
- worst-case null rejection;
- plug-in and pessimistic power; and
- the reason any combination is infeasible.

Expected direction of trade-offs is prospective: stricter bottleneck dominance
and headroom thresholds should increase construct separation but reduce task
yield; stricter non-ceiling/non-floor counts improve endpoint information but
also reduce yield; a smaller meaningful boundary requires more tasks. These are
design consequences, not predicted empirical results.

## Current state

`POWER_EXECUTION = NOT_AUTHORIZED`, `DELTA_I = NOT_FINAL`, and
`FORMAL_TASK_COUNT = NOT_FINAL`.
