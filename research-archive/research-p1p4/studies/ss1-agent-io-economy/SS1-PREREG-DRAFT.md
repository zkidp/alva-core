# SS1 Preregistration Draft

Status: `DESIGN_ONLY_DRAFT`  
Formal execution: `NOT_AUTHORIZED`

Implementation baseline: `zkidp/alva-core` commit
`df703000f353addf4f680482fec50829f48c34a9` on
`codex/core-substrate-v1`.

## Design

SS1 is a paired, randomized, two-arm study of agent-facing interface economy.
It uses one frozen Substrate V1 binary. Arm V exposes decomposed discovery,
mutation, diff, and check interactions with expanded schemas/responses. Arm C
exposes compact-v1 discovery and compound operations. Backend semantics,
obtainable semantic atoms, mutation capabilities, task inputs, model, verifier,
and budgets are invariant.

The formal population is 120 fresh tasks, balanced as 15 tasks in each of eight
strata. Each task receives three independent sessions per arm, producing 720
formal sessions. Sixteen separate pilot-only tasks support blinded calibration
and never enter confirmatory analysis.

## Hypotheses and analysis

The inferential unit is task. For correctness, each task/arm score is the mean
of three binary verifier results. The paired difference is Compact minus
Verbose. A one-sided paired t test at nominal alpha 0.04 tests non-inferiority against
an absolute margin of -0.075. The primary nominal alpha is 0.04, prospectively
calibrated by 50,000 selected-design null-boundary simulations.

For interaction burden, the frozen provider-normalized total is summed across
the three sessions for each task/arm. Provider-reported total is used directly;
reasoning is never added if it is already a subset of output/total. The primary
paired estimand is `mean(log(Tokens_C/Tokens_V))`. Ten percent is the SESOI.
A one-sided paired t test at nominal alpha 0.04 tests whether the mean is below
`log(0.90)`. Both co-primary tests must pass; this
intersection-union rule requires no alpha split.

Report effect estimates and confidence intervals regardless of decisions.
Secondary endpoints include input/output/reasoning/cached/non-cached tokens,
tool-result components where measurable, turns, tool calls, failed/rejected
calls, check calls, repeated information, and wall-clock latency. Wire bytes are
engineering-only.

## Randomization and masking

After task and artifact freeze, a committed seed generates a blocked schedule
balanced by stratum, task, arm, replicate, and execution block. Arm order within
task is randomized. The task statement and verifier are arm-neutral. Primary
analysis operates on masked arm IDs; decoding occurs after analysis output and
hashes are frozen.

## Missingness and incidents

Every scheduled session must end with a valid disposition. Step-cap sessions
with a valid verifier result remain in correctness. Infrastructure failures
before a valid result follow the frozen outcome-blind incident policy and never
overwrite evidence. Missing provider usage for either side of a task pair holds
the token primary; wire/token estimation is prohibited. There are no
outcome-based task exclusions.

## Decision

- `PASS`: correctness non-inferior, token reduction significant, no safety
  failure.
- `MIXED`: exactly one co-primary passes, no safety failure.
- `FAIL`: neither co-primary passes, no safety failure.
- `SAFETY_FAILURE`: a frozen arm-integrity, atomicity, evidence, verifier, or
  failed/rejected-mutation safety condition is met.

No secondary endpoint can turn MIXED/FAIL into PASS.

## Confirmatory/exploratory boundary

Confirmatory analyses are limited to the two co-primary tests and the frozen
safety rule. Stratum effects, mediation by repeated information, task-family
heterogeneity, latency tails, and operation-specific behavior are exploratory
unless separately promoted before schedule freeze. Historical E4/E5 outcomes
are not observations in SS1.

## Lifecycle

This draft may authorize neither candidate/model work nor a schedule. Required
order: design review → task authoring/calibration authorization → arm and task
freeze → telemetry/schedule rehearsal → formal execution authorization → run →
masked analysis → decode → interpretation.
