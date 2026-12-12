# ALVA-ECO-01 proposed confirmatory design

Status: **DESIGN ONLY / NOT AUTHORIZED FOR EXECUTION**.

This is not EFF-02 and does not test correctness superiority.

## Research question

Does constrained mechanical propagation reduce model-mediated interaction burden while preserving correctness and safety?

## Population and treatments

- Create and zero-model qualify a fresh cross-entity evolution population; reuse no EFF-01 task, seed, trajectory, or selected family instance.
- Freeze the task generator and population before model execution.
- Freeze the exact constrained propagation implementation before qualification and do not tune it on outcomes.
- Compare a strong ordinary text-editing coding-agent arm with an otherwise identical constrained-mechanical-propagation arm.
- Use paired task instances with randomized/counterbalanced arm order, fresh sessions/checkouts, identical model-facing public task facts, model, budget, verifier, and host gates.
- Preserve all scheduled outcomes; no retry, replacement, or outcome-dependent exclusion.

## Primary endpoint

**Model-mediated mechanical-edit request count per task.**

Count generation turns whose dispatched mutations perform mechanically required signature/caller propagation, using a pre-frozen, zero-model classifier tied to the qualified reference propagation set. The unit of analysis is the task pair. Failed and censored tasks remain in the intention-to-treat denominator under a predeclared rule.

Selection rationale:

- it directly operationalizes work moved out of the model-mediated loop;
- it is auditable from action records and reference propagation sets;
- it is portable across provider tokenization/cache changes;
- it does not depend on which EFF-01 endpoint showed the largest contrast.

Provider tokens per task and request ordinal of stable mechanical closure are secondary efficiency/mechanism endpoints.

## Correctness non-inferiority / harm guardrail

Correctness is not a superiority endpoint. Use paired final task correctness with regression correctness required in both arms. Candidate absolute non-inferiority margins for independent review are:

- **5 percentage points:** strict; limits tolerated practical harm but may require a large population when baseline success is moderate or low.
- **7.5 percentage points:** aligns with a small but operationally material loss while improving feasibility; it must be justified against deployment stakes, not EFF-01's observed difference.

No margin is selected in SYNTH-03. The final margin, estimand, one-sided confidence level, missingness rule, and analysis method must be frozen before power/sample-size authorization. Both intention-to-treat and paired transition tables must be reported. A positive efficiency conclusion is disallowed if the chosen correctness non-inferiority guardrail fails.

## Safety hard guardrail

Use zero-tolerance event criteria for:

- accepted stale writes;
- partial application/publication;
- dangling-reference publication;
- invalid integration publication;
- unresolved-hole publication.

Report exact event counts, task/run denominators, exposure opportunities, and exact one-sided confidence bounds. Any qualifying treatment safety event blocks a positive overall disposition, even if the efficiency primary passes. Zero observed events must be phrased as no observed regression, not zero risk.

## Secondary endpoints

- Provider input, cached input, output, and total tokens per task; cached input is not deducted.
- Generation requests, tool calls, wall time, and operator local runtime.
- Stable mechanical-closure request ordinal and requests remaining after closure.
- Operator adoption, invocations, files/entities touched, and automatic-check results.
- Semantic-value closure as a secondary mechanism endpoint only; it is not a correctness proxy.

## Comparator strategy

The primary comparison uses a strong ordinary text-editing agent baseline. A separately powered or clearly secondary comparator should, where technically feasible, provide conventional AST/LSP/refactoring-assisted signature change with the same public task, model, budget, checks, and verifier. This distinguishes generic mechanical offload from ALVA-specific contribution. Comparator feasibility and fidelity must be zero-model qualified before any model run.

## Second-model replication

After the primary model's complete frozen analysis, execute an independently scheduled replication on a second preselected model using the same population, arms, endpoints, gates, and no tuning. Report models separately first. Do not pool unless a hierarchical or meta-analytic plan was prospectively frozen.

## Power and sample-size requirements

Power analysis occurs only after independent review selects the primary estimand and correctness margin. It must:

- use pilot variance/distribution information only for nuisance-parameter planning, not effect cherry-picking;
- account for paired/count-valued primary outcomes, zero inflation, censoring, and task-family clustering;
- power the efficiency primary while also ensuring adequate precision for the correctness non-inferiority guardrail;
- include multiplicity handling for any confirmatory secondary endpoints;
- include attrition/infrastructure-invalid allowances without replacement of scientific failures;
- predeclare minimum family/archetype diversity and maximum concentration;
- include sensitivity across defensible nuisance assumptions rather than assuming the EFF-01 effect reproduces.

No formal N, task set, non-inferiority margin, or execution authorization is created here.

## Generalization boundary

Any ECO-01 conclusion is limited to the frozen models, fresh task population, operator implementation, comparator implementations, and execution environment. It cannot establish all-language, all-task, or uniquely ALVA-specific benefit without the corresponding comparator and replication evidence.
