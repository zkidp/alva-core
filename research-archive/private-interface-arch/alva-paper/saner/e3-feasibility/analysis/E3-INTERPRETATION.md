# E3 interpretation (reframed narrative for Paper 1)

Status: post-hoc synthesis of the frozen analysis + exploratory robustness
suite. Everything labeled exploratory is exactly that; the confirmatory
tests are unchanged (PRIMARY-RESULTS.json).

## What E3 established (confirmatory)

1. **Prospective mechanism test, negative.** The preregistered experiment
   did NOT support operation granularity as a universal explanation:
   A1 (matched) mean delta = -2.17, p = 0.284; A2 (specificity) = -3.28,
   p = 0.229; SESOI relative threshold missed (19.7% < 25%). Guardrail B
   was comparable on matched tasks (100%/100% window reach) and broadly
   comparable overall (task-level B_delta mean -0.06, p = 0.69), with the
   only notable deviation that neutral-arm HIGH reach (62.5%) was lower
   than LOW (75%) - driven mainly by N07 (HIGH 0/2).
2. **Quality facts that strengthen the paper.** 96/96 runs attempt 1,
   termination OK, hidden-verifier pass, single binary/fingerprint, full
   provenance, frozen analysis, and a pre-specified stopping point.

**Recommended single-sentence wording for E3 (avoid claiming E3 alone
proves an interface effect):**

> E3 did not confirm the preregistered granularity hypothesis. Point
> estimates generally favored the HIGH interface on matched tasks, but
> uncertainty was substantial and between-task heterogeneity dominated the
> average effect.

Across the whole study (E1/E2 + E3), the phenomenon-level claim is carried
by E1/E2:

> Across the study, interface design affects agent interaction behavior,
> but E3 shows that the magnitude and even expected generalization of this
> effect are strongly task-dependent.

## What the robustness suite adds (exploratory)

- **Effect magnitude + uncertainty, not just p-values.** Bayesian
  hierarchical: mu_matched = -2.1 with a 95% HDI that straddles 0
  (see BAYESIAN-RESULTS.json); between-task heterogeneity tau is large
  (several calls), which is the real story.
- **Two-part reachability/churn.** Zero-window tasks (N03/N07/N11) enter
  through the reach part without imputation; composite expected churn is
  reported descriptively (TWOPART-RESULTS.json).
- **LOO.** Neither A1 nor A2 hinges on a single task
  (LOO-RESULTS.json).
- **Task moderator (blinded, C1-frozen covariates).** ALL evaluated
  moderators are reported (MODERATOR-RESULTS.json): fan-out rho = -0.52
  (p = 0.082, n = 12 matched), touched_functions rho = -0.52, mutations
  rho = -0.35, loc rho = -0.35, modules rho = 0.25, call_depth rho = -0.25.
  Fan-out and touched_functions are two related measures of the same
  construct; the paper should say "two related measures of coordination
  burden showed the same exploratory association", not "two independent
  signals". This turns heterogeneity from an observation into a testable
  (still exploratory) hypothesis.
- **Independent verifier cross-check.** The hidden verifier rejects the
  pristine fixture for all 24 tasks and accepts all 96 committed states
  (verifier-crosscheck/REPORT.md). Recommended wording: an independent
  cross-check "strengthened confidence that the observed interaction
  trajectories corresponded to genuinely correct final program states" -
  it validates the verifier implementation / final-state correctness /
  outcome integrity, not the whole "interaction cost" construct.
- **Bayesian diagnostics (16).** Split-R-hat <= 1.001, bulk ESS >= 8.8k,
  acceptance 0.41; prior sensitivity: tau median 5.82-6.11 and
  P(mu_matched < 0) 0.892-0.905 across five priors (not prior-dominated);
  posterior predictive checks pass for the observed mean and SD
  (BAYESIAN-DIAGNOSTICS.json).

## Directional vs. inferential language for the Bayesian results

P(mu_matched < 0) = 0.89 and P(diff < 0) = 0.88 are **directional
evidence**, not Bayesian significance. The defensible reading:

> posterior mean modestly favors HIGH; the 95% HDI crosses zero; between-
> task heterogeneity tau is large; the out-of-sample directional
> probability for a new matched task drops to 0.63.

That is an "uncertain but structured" result, not a positive finding.

## Proposed claims for Paper 1

Supported (confirmatory):

> Agent-facing interface design measurably changes coding-agent
> interaction trajectories, but the effect is strongly task-dependent;
> our preregistered experiment does not support operation granularity as
> a universal explanation.

Exploratory (must be labeled as such):

> The observed heterogeneity suggests that interface affordances interact
> with task coordination structure, with the largest behavioral changes
> appearing in discovery/inspection rather than mutation activity.

Not claimed: that E3 is positive, that E3 alone establishes an interface
effect, that P(mu<0)=0.89 is Bayesian significance, that a non-significant
difference implies equivalence, or that the exploratory moderator result
is causal.

## Discussion core sentence (with the mandatory qualifier)

> The main lesson from E3 is therefore not that richer operations
> uniformly reduce agent interaction cost, but that the usefulness of an
> interface affordance depends on the coordination structure of the task
> to which it is applied.

> This interpretation is exploratory: the coordination-burden association
> was identified after the preregistered analysis and requires prospective
> validation on new tasks.

Future-work prediction (to preregister in E4, if it is ever run):

> coordination burden up => relative benefit of HIGH up.

## Power / design implication (from observed heterogeneity)

Matched task-level effect SD ~ 6.4 calls with mean -2.17. Rough 80%-power
task counts for a future replication: ~43 matched tasks for a 2.75-call
effect, ~69 for the observed 2.17-call effect. This motivates a separate,
newly preregistered replication with more task diversity (E4) rather than
adding repetitions to the existing 24 tasks (optional continuation
would weaken the clean stopping story).
