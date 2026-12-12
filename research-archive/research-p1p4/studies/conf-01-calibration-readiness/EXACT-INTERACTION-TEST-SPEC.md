# Exact Task-Paired Interaction Test — Implementation Specification

For each formal task, `d_t = Y_CONST - Y_BEHAV ∈ {-1,0,1}`. The two prospective
strata provide independent trinomial task-difference samples. The statistic is
the difference between their task-level means:

`INTERACTION = D_C - D_B`.

For boundary `delta_I`, the one-sided p-value is the supremum probability of a
statistic at least as large as observed over all two-stratum trinomial nuisance
parameters satisfying:

`E[d|C] - E[d|B] <= delta_I`.

`implementation/exact_interaction_test.py` enumerates every finite trinomial
count state. It maximizes the exact tail by deterministic branch-and-bound over
the four free categorical coordinates. Each search box has two conservative
upper bounds: a categorical-product total-variation bound and an interval
multinomial-polynomial bound. The smaller remains an upper bound. The reported
p-value is the global upper bound, never the incumbent lower estimate.

The optimizer reports its lower incumbent, conservative upper p-value, gap,
box count, and convergence. A result is admissible only when the frozen gap
tolerance is met. The implementation inverts the same one-sided test by
deterministic bisection to provide a 95% lower confidence bound.

Primary alpha is exactly `0.05`. No session-level, unpaired, asymptotic logistic,
or ordinary-bootstrap substitute is allowed. If convergence/upper-bound
validation fails at the future frozen sample size, the state is
`HOLD_CONF_EXACT_TEST_IMPLEMENTATION`; no calibration or formal execution may
proceed.

CONF-01 validation exhausts the complete `n=1` observed support and separately
covers `n=3` all-tie, maximum-discordance, null-boundary cases, and an independently
implemented dense-lattice nuisance search. The independent search is a lower
check: every dense-grid value must be no greater than the branch-and-bound
reported upper bound.
