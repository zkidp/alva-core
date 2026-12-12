# ALVA-ECO-00 final status

Disposition: **`ALVA_ECO_00_CONFIRMATORY_COST_PROHIBITIVE`**.

The confirmatory contract is statistically specified and zero-model validated, but execution is not authorized. The 5pp correctness non-inferiority guardrail, not the efficiency endpoint, controls the design:

- `N_efficiency = 149` pairs.
- `N_correctness_NI = 1811` pairs.
- `N_required before balancing = 1811`; rounded up to 1,824 for 24-cell balance.
- 76 tasks per difficulty-by-archetype cell.
- 3,648 primary-model positions and 3,648 replication-model positions.
- Maximum two-model generation-call budget: 175,104.
- EFF-01 nuisance projection: approximately 557,723,872 provider tokens and 159.91 serial wall hours across both models; maximum authorized token envelope 1,751,040,000.

The primary method is a simulation-calibrated studentized paired mean test. The ordinary nominal Student-t method was rejected because it exceeded the frozen type-I criterion under left skew; the frozen calibrated method's maximum empirical type-I error was 0.047615. Correctness uses a conservative paired-trinomial bound with exact Clopper-Pearson components. Classifier replay accuracy was 100% on 48 EFF-01 slots.

Primary model: `gpt-5.6-luna`, high. Second model frozen: `gpt-5.6-sol`, high, to run only after primary analysis freeze and separate resource authorization. An independent conventional refactoring comparator is not feasible in the frozen environment, limiting ALVA-specific attribution.

No `ECO-01-EXECUTION-AUTHORIZATION.json` is created. Margins, power, scientific threshold, and population are not loosened to reduce cost.

Provider/model calls: 0. Input-token calls: 0. Treatment runs: 0. Core modified: no. Historical evidence modified: no.
