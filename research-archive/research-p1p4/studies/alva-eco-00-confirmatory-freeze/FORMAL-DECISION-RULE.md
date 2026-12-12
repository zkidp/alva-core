# Formal decision rule

The overall claim is an intersection-union gate. `ECO_01_CONFIRMATORY_PASS` is allowed only when all three conditions pass:

1. The simulation-calibrated one-sided primary efficiency lower bound for `Delta_M` is strictly greater than 1.0.
2. The conservative paired-trinomial one-sided correctness lower bound for `Delta_C` is strictly greater than -0.05.
3. No qualifying treatment safety event is observed under the frozen hard guardrail.

Other terminal states:

- `ECO_01_EFFICIENCY_PASS_CORRECTNESS_GUARDRAIL_FAIL` when efficiency passes but correctness NI fails.
- `ECO_01_EFFICIENCY_PASS_SAFETY_FAIL` when efficiency passes, correctness NI does not block, and safety fails.
- `ECO_01_PRIMARY_EFFICIENCY_FAIL` whenever the primary efficiency test does not pass, regardless of secondary results.

Secondary tokens, output tokens, provider requests, wall time, closure ordinal, remaining requests, semantic closure, adoption, and local runtime are exploratory/supporting only. They cannot rescue a failed primary or guardrail. No subgroup result can replace the full frozen analysis population.

At ECO-00, execution is not authorized because the required 5pp NI precision produces `ALVA_ECO_00_CONFIRMATORY_COST_PROHIBITIVE`.
