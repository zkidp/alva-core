# Frozen descriptive analysis contract

The 12 tasks, not 96 sessions, are the primary aggregation units. Each task's
arm correctness is the mean of its four model/replicate outcomes. Report all
12 paired differences and all 48 replicate-level transitions, including nulls
for infrastructure-invalid outcomes. Never impute such outcomes as failures.

Sum two replicates within task/model/arm before computing Compact / Normal
total-provider-token ratios. Report 24 ratios, separate model geometric and
median ratios, and lower/equal/higher counts. Cross-model synthesis averages
log ratios within task; do not pool raw token units across providers.

Exploratory uncertainty uses 10,000 task-block bootstrap samples, fixed seed
20260916, percentile endpoints at sorted indices 249 and 9749. Bootstrap the
12 task correctness differences, 12 per-model task log ratios and 12 averaged
cross-model log ratios. Preserve every task's internal pairing. If any required
task value is missing, that full-population interval is null. These intervals
are descriptive, small-sample and conditional on this population; they are not
significance tests, a noninferiority test, or a post-hoc success gate.

Show repository results separately by provider, including token ratios,
correctness, action and error counts. Report all safety endpoints with their
observed denominators and missingness. Provider accounting retains input,
cached, output and total tokens; cache is never subtracted. Churn indicators
are descriptive and use the frozen lexical definitions. No dollar comparison
is planned because provider/time-dependent prices are not frozen here.

Only the user's four bounded interpretations are permitted. Their qualitative
criteria remain unchanged: support requires both-model token direction and no
clear correctness/safety deterioration or single-repository/task dependence;
heterogeneity is reported as model-dependent; absence of economy is not
replicated; material negative correctness/safety evidence is a harm signal.
No new percentage threshold will be introduced after observing the results.

No real analysis entry point may run before all 96 slots have immutable,
validated terminal/explicit-infrastructure dispositions. Smoke and qualification
are never included in scientific counts or effects.
