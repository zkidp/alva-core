# E5 — Selective Semantic Leverage Confirmation

> Date: 2026-08-30  
> Status: **DRAFT REVISION 6 — AUTHORIZATION-BINDING REVIEW PASS; SIZE VALIDATION ELIGIBLE FOR PROTOCOL-OWNER AUTHORIZATION**
> Study role: fresh confirmatory follow-up to the E4 architecture tournament  
> Decision boundary: this document does not freeze the task set, sample size,
> model identity, runner, tool schemas, analysis implementation, or execution.

## 0. Study purpose and exclusions

E5 asks one narrow question:

> When a pre-existing semantic affordance matches an independently authored
> task's authoritative semantics, does the shortlisted HYBRID interface provide
> reproducible incremental value over TEXT on fresh tasks?

This is an **architecture-level** comparison. E4 HYBRID bundles the TEXT
editing surface with semantic observation/control capabilities and three
semantic mutation affordances. Therefore, a HYBRID-over-TEXT result identifies
the incremental effect of the complete HYBRID treatment, not the isolated
causal effect of mutation affordances. Affordance adoption can provide
mechanism-consistent evidence, but E5 does not randomize affordance presence
within HYBRID and must not claim affordance-level causality.

E5 is not:

- another four-arm TEXT / TEXT+VERIFY / HYBRID / FULL tournament;
- another operation-granularity experiment;
- a repair or extension of E4 tasks;
- an opportunity to add operations after observing E4 outcomes;
- an adaptive tool-exposure experiment;
- an evidence-sufficiency experiment; or
- authorization to run a model.

The E4 signal was localized: the net HYBRID advantage over TEXT came from two
`set_effect` tasks. E5 therefore tests whether selective semantic leverage
prospectively repeats on fresh tasks and whether it extends beyond that single
affordance family.

## 1. Research questions

### RQ1 — HYBRID applicable-task leverage

On preregistered affordance-applicable tasks, does HYBRID provide a practically
meaningful improvement in task-level verifier success over TEXT?

For applicable task set \(A\):

```text
Delta_app = mean_t in A (Success(t, HYBRID) - Success(t, TEXT))
```

### RQ2 — Breadth

Is any HYBRID benefit distributed across at least two of the three frozen
semantic-affordance families, rather than being driven by `set_effect` alone?

### RQ3 — Selectivity and fallback

Does static HYBRID avoid indiscriminate semantic-operation use on neutral tasks
while retaining text editing as a reliable fallback?

### RQ4 — Cost

What prompt, schema, interaction, and wall-time cost accompanies any confirmed
correctness leverage?

E5 does not hypothesize that HYBRID is cheaper than TEXT. The relevant question
is what transparent interface tax accompanies any incremental correctness.

## 2. Experimental arms

E5 has exactly two arms.

### TEXT

The E4 TEXT treatment is retained as closely as possible:

- source editing;
- the ordinary compiler/project check;
- the minimum read/search/write surface required by TEXT; and
- no semantic mutation affordance.

### HYBRID

The shortlisted E4 treatment identity is retained:

> TEXT by default, with optional semantic affordances.

The available semantic-affordance families are exactly:

```text
set_effect
rename_entity
migrate_signature
```

E5 must not add a new semantic-affordance family. New schema- or
contract-migration operations belong to a later experiment.

### Static exposure

All three semantic affordances are visible in every HYBRID run, including both
applicable and neutral tasks. E5 must not expose only the task-matched operation.
Dynamic or predicted exposure would define a different treatment and is
reserved for E6.

Before formal freeze, exact TEXT and HYBRID tool schemas, runner behavior,
binary identity, step caps, and verifier interface must be pinned. The candidate
HYBRID treatment may be labeled `HYBRID-E5-CANDIDATE-v1` during preparation,
but that label does not itself establish treatment identity or freeze.

Any observed use of `set_effect`, `rename_entity`, or `migrate_signature` is
reported as adoption telemetry and mechanism-consistent evidence. It must not
be described as a separately randomized treatment effect.

## 3. Candidate design and sample-size freeze

The original planning design was:

| Task class | Candidate formal count |
|---|---:|
| `set_effect` applicable | 10 |
| `rename_entity` applicable | 10 |
| `migrate_signature` applicable | 10 |
| Neutral | 18 |
| **Total** | **48** |

Each task is assigned to two arms with three stochastic replicates:

```text
48 tasks × 2 arms × 3 replicates = 288 candidate formal sessions
```

The 48-task/288-session design is not a preferred target and has no status
beyond being one candidate implied by the power grid. Before the first model
call, an outcome-independent precision/power simulation must determine the
formal task count. It must not reduce E4 to one plug-in variance estimate.

The outcome-independent power simulation must follow the data-generating and
calibration procedure in `POWER-SIMULATION-SPEC.md`, which is the sole normative
source for simulation mechanics. In particular, scenario truth is defined on
probability-scale marginal effects; family and effect-group targets are
calibrated separately; zero-target groups must have zero calibrated marginal
effect; and probability-support failures are reported as `INFEASIBLE` rather
than clipped.

The scientific scenario constraints include task-level baseline variation,
within-family heterogeneity, three-replicate discretization, and family-specific
effects. At minimum, the frozen scenario grid must cross:

| Dimension | Required values |
|---|---|
| Baseline success | 0.40 / 0.60 / 0.80 |
| Overall true effect | 0.10 / 0.15 / 0.20 / 0.25 |
| Family heterogeneity | low / E4-like / high |
| Effect pattern | distributed / two-family / `set_effect`-only |

E4 may inform plausible heterogeneity scenarios, but repaired/defective tasks
and the localized E4 signal must not be treated as a stable variance estimate.

The simulation must separate two operating characteristics:

1. **Statistical-detection power:** at a realized true overall effect of +0.15,
   the probability that the frozen one-sided paired test rejects the no-benefit
   null must be at least 80% under the frozen design-adequacy scenarios.
2. **Full-H1 decision probability:** because H1 also requires the observed
   estimate to reach +0.15, `P(H1_PASS)` must be reported separately at true
   effects +0.10, +0.15, +0.20, and +0.25. It is not required to reach 80% at
   the +0.15 boundary; candidate design adequacy for the full decision is
   evaluated at larger effects specified in the power-simulation protocol.

For every scenario, report separately:

```text
P(p < .05)
P(observed Delta_app >= .15)
P(H1_PASS)
```

The simulator must calibrate parameters so the realized marginal effect equals
the scenario's declared effect, or explicitly report the realized effect and
classify the scenario by that realized value. Silent probability-ceiling
clipping is prohibited.

It must also report breadth-gate classification under distributed, two-family,
and `set_effect`-only patterns, plus neutral-safety pass probability when the
true neutral delta is 0, -0.05, -0.10, and -0.15.

If the candidate design is inadequate, task count should be increased before
replicate count because task is the inference unit. Once formal execution is
frozen, N must not change in response to E5 outcomes.

The task, not the session, is the inference unit. For each task and arm:

```text
Success(t, a) = verifier PASS count / 3
```

Three replicates provide task-arm values of 0, 1/3, 2/3, or 1 without treating
the replicate sessions as independent population samples.

## 4. Applicable and neutral task definitions

Applicability is fixed before model execution and never inferred from whether
an agent later invokes an affordance.

### Applicable task

A task belongs to one affordance family if and only if the affordance can
directly satisfy at least one load-bearing semantic obligation explicitly
authorized by the authoritative task statement.

Within each family, the counts should differ by at most one between:

- single-intent tasks; and
- mixed-intent tasks in which the affordance satisfies only part of the target
  state and normal text editing remains necessary.

If a family quota is odd, the quota table must freeze which intent class
receives the extra task before candidate authoring. The extra-task assignment
must be balanced or rotated across families where the final family count permits.

This balance prevents E5 from reducing to toy tasks that merely restate an
operation name.

### Neutral task

A task is neutral if none of the three HYBRID affordances can directly satisfy
a load-bearing obligation. Neutral tasks must be balanced across low, middle,
and high coordination demand and must not be systematically easier than the
applicable tasks.

### Evidence sufficiency

Only evidence-sufficient tasks may enter E5. The authoritative statement must
provide enough normative information to adjudicate success. Tasks whose core
question is whether the requirement itself is underspecified belong to the
separate task-sufficiency research line and are excluded from E5.

## 5. Task-authoring governance

Task authoring uses three separated roles.

### Author A — Statement and obligations

Author A produces only:

- the authoritative task statement; and
- the authoritative obligation set.

The statement must use natural task language. It must not name an E5 tool or
affordance or mimic a tool schema merely to cue routing. For example, “set the
effect of `fetch` to IO” is disallowed; a natural statement may instead explain
that `fetch` now performs external I/O and require the declaration and affected
behavior to reflect that change.

### Author B — Fixture and reference

Author B uses the frozen statement and obligation set to produce:

- the task fixture;
- a canonical text reference; and
- where applicable, an affordance-assisted reference.

### Reviewer C — Concordance auditor

Reviewer C does not participate in Author A or Author B work. Reviewer C audits
the complete chain:

```text
authoritative statement
  -> obligation map
  -> fixture
  -> reference solution
  -> hidden verifier predicate
```

Role assignments and independence evidence must be recorded before task freeze.

During E5 task construction and concordance review, Authors A/B and Reviewer C
must not use E4 trajectories, failed-run traces, agent mistakes, or
task-specific repair patterns as construction input. They may use the public
language specification, the semantics of the three affordances, and aggregate
E4 findings already reported in Paper 1. This restriction and each author's
attestation must be recorded.

## 6. Per-task concordance gate

Every formal task must pass all eight gates.

### G1 — Authoritative statement

Exactly one natural-language statement is identified as normative-authoritative.

### G2 — Obligation map

Every verifier predicate maps to a statement-authorized obligation, and every
load-bearing obligation maps to reference evidence and a verifier predicate.
No verifier-only obligation is permitted.

Required fields include:

| Field | Meaning |
|---|---|
| obligation ID | stable task-local identity |
| statement span | authoritative natural-language evidence |
| reference evidence | where the canonical solution satisfies it |
| verifier predicate | how the obligation is checked |

### G3 — Canonical reference PASS

The canonical reference must pass the hidden verifier in a clean isolated
workspace.

### G4 — Targeted wrong variants FAIL

At least two semantically targeted wrong variants must fail. A syntax error is
not sufficient. Each wrong variant must represent a plausible omission or
misinterpretation of a specific obligation.

### G5 — TEXT/semantic convergence

For every applicable task, a valid text-only reference and an
affordance-assisted reference must converge to an equivalent semantic target
state.

### G6 — Independent applicability audit

Reviewer C independently confirms that the designated affordance directly
satisfies a load-bearing obligation and that the other family labels are not
being assigned post hoc.

### G7 — Evidence sufficiency

Reviewer C confirms that the authoritative statement contains enough evidence
to support every load-bearing target-state obligation.

### G8 — Lexical non-cueing

Reviewer C confirms that the authoritative statement does not contain E5 tool
or affordance names, does not paraphrase a tool schema unnaturally, and does not
provide arm-specific routing instructions. The same statement bytes are used by
TEXT and HYBRID.

Failure of any of G1–G8 excludes the task from the formal set before freeze.

## 7. Candidate and reserve pools

Candidate-pool size is frozen only after power-based formal quotas are selected.
Every stratum must contain its formal quota plus a preregistered reserve surplus.
The surplus rule or ratio is frozen with the quota table before candidate slots
or content are created. Unselected qualified tasks form the predeclared reserve
pool. Neither authors nor reviewers may hand-pick the formal set from qualified
candidates.

### Deterministic candidate-to-formal selection

Before any candidate statement, fixture, obligation, reference, or verifier
content is authored, candidate IDs and stratum slots are generated and frozen.
An independent protocol owner who does not participate in task authoring or
qualification then generates a 256-bit secret selection seed from an operating-
system cryptographic random source and freezes only this public commitment:

```text
SHA256("E5-FORMAL-SELECTION-SEED-v1\n" + lowercase_seed_hex)
```

The seed remains confidential in independent custody through authoring,
candidate-byte freeze, qualification, and qualification-decision freeze.
Authors and Reviewer C must not have access to the seed or formal ranking.
Authors construct tasks only inside their preassigned slots. Task contents must
not be moved, copied, or swapped across candidate IDs after authoring begins.

The final task count and quota table are frozen after the power simulation and
before candidate content authoring. Applicable candidate slots are stratified
by:

```text
affordance family × single/mixed intent × coordination level
```

Neutral candidate slots are stratified by coordination level and any additional
matching variables declared in the frozen quota table. Candidate IDs and
stratum assignments are frozen before content authoring; qualification
decisions and all candidate bytes are frozen before formal selection.

After every candidate byte and qualification decision is frozen, the protocol
owner reveals the 64-character lowercase seed hex. The commitment is verified,
then qualified candidates within each stratum are ordered by ascending
hexadecimal:

```text
SHA256("E5-FORMAL-SELECTION-v2\n" + lowercase_seed_hex + "\n" + candidate_id)
```

The first `quota(stratum)` qualified candidates enter the formal set. Remaining qualified
candidates, in the same order, form that stratum's reserve sequence. Hash ties
are broken by ascending UTF-8 candidate ID. The domain separators, seed encoding,
and reveal stage are frozen by this draft. Candidate IDs must be assigned before
any candidate content exists and must not encode quality judgments.

The required sequence is:

```text
freeze IDs + stratum slots + secret-seed commitment
  -> author content into assigned slots
  -> freeze candidate bytes
  -> qualification
  -> freeze qualification decisions
  -> reveal and verify seed
  -> deterministic formal selection
```

The commit–reveal custody artifact must record at least:

```text
seed_commitment
commitment_timestamp
protocol_owner_identity
candidate_bytes_freeze_sha
qualification_freeze_sha
seed_reveal
reveal_timestamp
commitment_verified = true
```

The timestamps and freeze hashes must establish that commitment preceded all
candidate authoring and that reveal followed candidate-byte and qualification-
decision freeze. Hash equality without this chronology is insufficient.

If any stratum has fewer qualified candidates than its frozen quota, selection
stops with `HOLD_E5_FORMAL_STRATUM_QUOTA_UNSATISFIABLE`; candidates must not be
borrowed from another stratum and quotas must not be relaxed silently.

Reserve substitution is permitted only before the first formal model call, only
for a documented post-selection qualification or integrity failure, and only by
taking the next candidate in the affected stratum's frozen reserve order. After
the first formal model call:

- no task replacement is permitted;
- discovered defects require freezing the raw result and writing an amendment;
- any repaired rerun belongs to a separately labeled E5R sensitivity study; and
- repaired results must not be merged into the E5 primary result.

## 8. Primary outcome and hypothesis

### Primary outcome

The primary outcome is task-level hidden-verifier success:

```text
S(t, a) = (PASS_1 + PASS_2 + PASS_3) / 3
Delta_app = mean over applicable tasks of [S(t, H) - S(t, T)]
```

### H1 — HYBRID applicable-task leverage

The provisional smallest effect size of interest is +15 percentage points.
This corresponds to approximately one additional successful task-arm outcome
per 6–7 applicable tasks. It is materially smaller than the localized E4
`set_effect` separation while remaining large enough to justify testing the
additional HYBRID interface surface. It is a practical design threshold, not a
universal economic valuation of correctness.
Confirmation requires both:

1. `mean Delta_app >= +0.15`; and
2. a paired task-level sign-flip/randomization test with `p < .05`.

The exact test implementation, enumeration rule, tie handling, random seed or
exact enumeration method, and output schema must be frozen before execution.
The 180 candidate applicable sessions must not be analyzed as iid Bernoulli
observations.

The sign-flip procedure is the candidate primary test, not yet the frozen test.
Before power-based task selection, it must satisfy the sharp-null and
heterogeneous weak-null Type-I-error validation in `POWER-SIMULATION-SPEC.md`.
If it fails the frozen size rule, preregistration returns to HOLD and must adopt
a validated studentized task-level alternative before any formal freeze.

## 9. Breadth gate

An overall H1 pass does not establish multi-family HYBRID leverage unless:

- at least two of the three affordance families have task-level mean delta
  >= +0.10; and
- no family has catastrophic harm, provisionally defined as mean delta < -0.10.

The +0.10 family floor is a practical breadth threshold, preventing a single
additional session PASS from being treated as multi-family confirmation. Its
operating characteristics must be included in the frozen power simulation.

Interpretation is frozen as follows:

| Outcome | Permitted conclusion |
|---|---|
| H1 PASS and breadth PASS | The static HYBRID architecture provides incremental value across multiple affordance-applicable families in this testbed. Adoption supplies mechanism-consistent, not affordance-level causal, evidence. |
| H1 PASS but breadth FAIL and only `set_effect` reaches the family floor | Effect-family-specific HYBRID leverage replicated; broader multi-family leverage was not confirmed. |
| H1 FAIL | E5 provides no basis to upgrade HYBRID beyond the Paper-1 shortlist; TEXT remains the evidence-supported general default in this testbed. |

## 10. Neutral selectivity and safety gates

Neutral tasks are guardrails, not equivalence tests.

### Correctness guardrail

```text
Delta_neutral = mean_t in neutral [S(t, H) - S(t, T)]
Delta_neutral must be >= -0.10
```

If HYBRID loses more than 10 percentage points on neutral tasks, static HYBRID
fails the fallback-safety gate.

### Unexpected adoption guardrail

In the provisional design there are 54 neutral HYBRID sessions across 18
task-arm cells. Semantic mutation invocation must occur in no more than 5/54
neutral HYBRID sessions (9.26%). Six sessions would be 11.11% and fail the
10% guardrail. The exact integer acceptance threshold must be recalculated and
frozen if the neutral-task count or replicate count changes.

## 11. Adoption telemetry

Every HYBRID session records at least:

```text
affordance_available
matched_affordance
affordance_attempted
affordance_successful
wrong_affordance_attempted
fallback_to_text
final_verifier
```

The mechanism chain is reported as:

```text
OFFERED -> ADOPTED -> OPERATION SUCCESS -> TASK SUCCESS
```

Adoption-to-success relationships are observational mechanism evidence, not a
randomized mediation effect.

## 12. Cost outcomes

Key secondary outcomes are:

- provider-reported total input tokens;
- cached input tokens;
- non-cached input tokens;
- static schema tokens;
- dynamic conversational prompt tokens;
- all-run prompt-token summaries;
- PASS-run prompt-token summaries;
- completion tokens;
- wall time;
- API turns;
- tool calls;
- step-cap or timeout incidence;
- repair loops; and
- failed tool calls.

The accounting identity and provider-specific handling of cached tokens must be
frozen before execution. Static schema and dynamic conversational prompt tokens
must remain separable even when the provider reports only aggregate input usage;
any derived allocation rule must be deterministic and validated in rehearsal.

All-run cost and PASS-conditioned cost must be reported separately. Extra
prompt tokens per additional verifier PASS may be reported descriptively, but
E5 does not define a universal token-to-correctness utility function. Cost is a
secondary design input and is not an E6 authorization gate.

## 13. Exploratory moderators

The following are declared exploratory:

- dependent-site count;
- obligation count;
- single-intent versus mixed-intent;
- affordance family;
- fraction of the task directly covered by the affordance;
- position of first affordance use;
- fallback behavior; and
- coordination demand.

Coordination is not confirmatory because its earlier signal did not
prospectively replicate.

## 14. Formal freeze inputs

Before the first model call, freeze at least:

```text
TASKS.json
OBLIGATIONS.json
APPLICABILITY.json
REFERENCES/
VERIFIERS/
PROMPTS/
TOOL-SCHEMAS/
MODEL-CONFIG.json
ANALYSIS-PLAN.md
ANALYSIS-SCRIPT
RUN-SCHEDULE.json
BINARY SHA-256
CONTAINER DIGEST
```

`E5-FREEZE-MANIFEST.json` must record SHA-256 for every frozen input and the
identity of the authoring, audit, and authorization records.

## 15. Randomization and schedule

The complete formal schedule is generated before execution. It must balance:

- task order;
- arm order; and
- replicate order.

TEXT must not be completed as one temporal block before HYBRID. The schedule
generator and balance verifier must be frozen before execution.

## 16. Model identity and drift

The formal model record freezes:

- exact model ID;
- provider fingerprint;
- reasoning setting;
- sampling parameters;
- context and output limits; and
- maximum tool steps.

If the provider fingerprint changes during execution, formal execution stops.
The primary batch may either wait for the frozen fingerprint or be discarded
and restarted in full under a newly frozen fingerprint. Two fingerprints must
not be mixed in the primary result.

## 17. Retry policy

An infrastructure retry is permitted only if both conditions hold:

1. no valid model response was returned; and
2. no agent-directed workspace mutation occurred.

Examples include a provider connection failure before response or a container
failure before model interaction. Once a response or mutation exists, the run
is data and must not be rerun merely because it failed.

## 18. Stopping and outcome access

There is no outcome-based early stopping. The entire frozen matrix is run.

Integrity stop conditions include:

- hash mismatch;
- verifier leak;
- model fingerprint drift;
- broken isolation;
- wrong task or task version;
- wrong tool schema;
- corrupted runner; or
- schedule deviation.

After an integrity stop, subsequent data are quarantined and no outcome-based
repair is permitted.

During formal execution, operators may inspect only run lifecycle,
infrastructure status, hashes/fingerprint, and exception type. Aggregate
verifier results, arm win rates, family win rates, and adoption summaries remain
blinded until the full formal matrix is complete.

## 19. Permitted and prohibited post-hoc work

Permitted exploratory analyses include trajectory coding, Bayesian hierarchical
models, family decomposition, failure taxonomy, adoption analysis,
cost/correctness frontiers, and case studies. Every such analysis must be marked
exploratory or post hoc.

The following are prohibited for the primary result:

- replacing tasks because a family did not win;
- modifying an operation because it did not win;
- adding more `set_effect` tasks;
- deleting apparent outliers;
- raising the step cap;
- modifying a verifier;
- changing the model;
- increasing N based on interim outcomes; or
- merging repaired results into the primary dataset.

## 20. Architecture decision table

| E5 result | Architecture implication |
|---|---|
| H1 PASS, breadth PASS, neutral correctness safety PASS | General E6 Adaptive HYBRID preregistration becomes eligible. |
| H1 PASS, breadth FAIL | Do not enter general Adaptive HYBRID; only a separately preregistered family-specific follow-up is eligible. |
| H1 FAIL | E5 provides no basis to upgrade HYBRID beyond the Paper-1 shortlist; TEXT remains the evidence-supported general default in this testbed. |
| Neutral correctness safety FAIL | Static HYBRID is unsuitable as the default interface and general E6 is not eligible. |

The E6 authorization rule is exactly:

```text
E6_ELIGIBLE = H1_PASS and BREADTH_PASS and NEUTRAL_CORRECTNESS_SAFETY_PASS
```

Cost does not alter this Boolean gate. If E6 becomes eligible, observed cost
determines its design emphasis: lower cost motivates further optimization;
higher cost motivates testing whether adaptive exposure removes static schema
tax. Unexpected-adoption results remain a preregistered selectivity outcome and
must be reported, but the formal E6 eligibility gate above is not rewritten
after outcomes are known.

## 21. E6 boundary

Only an E5 result satisfying the exact H1, breadth, and neutral-correctness
safety conjunction may motivate general:

> E6 — Adaptive Semantic Exposure

The candidate E6 arms would be TEXT, STATIC HYBRID, and ADAPTIVE HYBRID. An
affordance registry, applicability engine, and dynamic tool exposure are out of
scope for E5 and must not be added to the E5 treatment.

## 22. Zero-model validator requirement

Before formal authorization, a deterministic zero-model validator must report:

```text
all formal task hashes valid
all authoritative statements present
all obligation maps valid
all canonical references PASS
all targeted wrong variants FAIL
all applicable classifications independently audited
all neutral classifications independently audited
all applicable text/semantic convergence checks PASS
all lexical non-cueing checks PASS
all task-author independence attestations present
selection-seed commitment verified after reveal
formal selection reproduced from frozen strata, quotas, IDs, revealed seed,
and ordering rule
model configuration frozen
tool schemas frozen
schedule frozen and balanced
analysis implementation frozen
```

The validator must fail closed and produce a machine-readable report. Only a
subsequent explicit protocol-owner record may change status to
`E5_FORMAL_AUTHORIZED`.

## 23. Current authorization boundary

```text
E5 preregistration drafting          : AUTHORIZED
power-simulation specification       : AUTHORIZED
power-simulation implementation      : AUTHORIZED
unit tests / reduced synthetic smoke : AUTHORIZED
full power-simulation execution      : NOT AUTHORIZED BEFORE SCRIPT REVIEW
task-authoring infrastructure        : AUTHORIZED
task candidate authoring             : NOT AUTHORIZED BY THIS DRAFT
formal task selection/freeze          : NOT AUTHORIZED
model calls or rehearsals with a model: NOT AUTHORIZED
formal execution                     : NOT AUTHORIZED
adaptive exposure development        : NOT AUTHORIZED
new semantic affordance development  : NOT AUTHORIZED
```

The narrow claim E5 is designed to test is:

> A static HYBRID interface containing pre-existing task-matched semantic
> affordances provides reproducible incremental value over TEXT on fresh
> applicable tasks, with observed affordance adoption supplying
> mechanism-consistent rather than affordance-level causal evidence.

If supported, the subsequent control architecture can be studied as three
separate decisions:

```text
Evidence Gate -> Affordance Gate -> Commit Gate
```

E5 addresses only the middle capability question after evidence sufficiency has
already been established.

## 24. Blocker closure record

Revision 2 addressed the four initial preregistration-review P0s without
authorizing execution:

| Blocker | Revision-2 disposition |
|---|---|
| P0-01 architecture-level causal claim | The estimand and permitted claim now apply to the complete HYBRID architecture; adoption is explicitly mechanism-consistent rather than affordance-level causal evidence. |
| P0-02 weak breadth gate | At least two families must reach `Delta_family >= +0.10`, with no family below `-0.10`; operating characteristics must be simulated. |
| P0-03 candidate-selection freedom | Selection is deterministic within frozen strata and quotas; reserve substitution follows the same frozen order and quota failure stops closed. |
| P0-04 E6/cost ambiguity | E6 eligibility is the exact conjunction of H1, breadth, and neutral-correctness safety; cost is secondary design input only. |

Revision 2 also adds the preregistered power-simulation scenario grid and 80%
target, SESOI rationale, G8 lexical non-cueing, the E4-trajectory authoring
restriction, and separate cached/non-cached/schema/conversational token
telemetry.

Revision 3 closes the two conditional-pass blockers:

| Blocker | Revision-3 disposition |
|---|---|
| P0-05 power/decision-boundary conflict | Statistical-detection power at true +0.15 is separated from full-H1 decision probability; the latter is reported across +0.10/+0.15/+0.20/+0.25 and is not required to reach 80% at the SESOI boundary. |
| P0-06 candidate-ID assignment freedom | Candidate IDs and stratum slots are frozen before any candidate content is authored; content cannot be swapped across IDs. Revision 4 further hides the ordering through commit–reveal. |

Revision 3 also requires realized-effect calibration or disclosure, breadth and
neutral-safety operating characteristics, and correct session/cell terminology
for the unexpected-adoption guardrail.

Revision 4 closes the four power-spec audit blockers:

| Blocker | Revision-4 disposition |
|---|---|
| P0-07 primary-test weak-null validity | The candidate sign-flip test must pass sharp-null and heterogeneous weak-null size validation or be replaced before freeze. |
| P0-08 slot favoritism | Formal ordering is hidden during authoring via an independent 256-bit seed commitment and revealed only after candidate and qualification freeze. |
| P0-09 family truth contamination | Power scenarios calibrate probability-scale marginal effects separately by family, including exact-zero inactive families. |
| P0-10 odd-N intent balance | Single/mixed counts may differ by at most one; odd extras are assigned in the frozen quota table. |

Revision 4 also removes the fixed 60-task candidate pool, removes undefined
cost acceptability, and removes duplicate static-schema token telemetry.

Revision 5 closes P0-11: this parent preregistration no longer defines a stale
bounded-additive DGP. `POWER-SIMULATION-SPEC.md` is the sole normative source
for simulation generation and calibration mechanics; this document retains the
scientific estimands, scenario requirements, decision thresholds, and governance
boundaries.

Revision 6 closes P0-12 at the governance layer. A formal power-simulation
authorization must bind the exact simulation script, phase config, power spec,
this preregistration, environment lock, scenario count, studies per scenario,
and calibration size. Any mismatch stops before execution at
`HOLD_E5_POWER_AUTHORIZATION_BINDING_MISMATCH`. A size PASS record must also
bind its exact config and result bytes, which are reverified before any
operating-characteristic phase. This revision does not authorize either formal
simulation phase.

The independent P0-12 review passed these binding mechanics. The next allowed
step is to freeze the exact 594-scenario size input and generate a `REQUESTED`
record for protocol-owner inspection. No formal run is authorized until an
exactly matching `AUTHORIZED` record exists.
