# CONF-00 — Unified Bottleneck-Alignment Confirmatory Study

## Frozen design state

- Research start: `4fced7c3956c6494ab3752a76493602dfc5d323d`
- Design status: `FROZEN / PASS`
- Theory target: `T4 / THEORY_CANDIDATE`
- Calibration execution: `NOT_AUTHORIZED`
- Formal task generation and execution: `NOT_AUTHORIZED`
- Model-generation calls in CONF-00: `0`
- Input-token calls in CONF-00: `0`

CONF-00 freezes a prospective study architecture. It does not qualify a task
template, set the final meaningful-effect boundary, determine a formal sample
size, create a formal task, or produce an outcome.

## Sole theory target

> Support can change end-to-end behavior only when it targets an active task
> bottleneck and leaves enough usable repair opportunity.

This remains a `THEORY_CANDIDATE`. T1 mechanical validity, T2 faithful
delivery, and T3 agent-action reachability remain design criteria and measured
implementation gates. They are not additional hypotheses and cannot substitute
for the T4 correctness interaction.

## Research question

For prospectively classified construction-limited and behavioral-closure-
limited maintenance tasks, does the relative correctness effect of bounded
construction support versus bounded behavioral support reverse in the direction
predicted by bottleneck alignment?

The confirmatory prediction is a positive task-level interaction. Alignment is
fixed before formal outcomes: `C × CONST_SUPPORT` and `B × BEHAV_SUPPORT` are
aligned; the cross-pairs are misaligned.

## Common execution contract

All three arms use the same frozen source language, model snapshot, reasoning
setting, source/task bytes, provider response policy, coding tools, text-mutation
authority, check/verifier execution path, request limits, token limits, wall-time
limits, stop conditions, and scoring. Only the bounded support payload specified
in `SUPPORT-SPEC.md` differs.

No arm receives semantic navigation, semantic mutation, a transaction
treatment, an obligation ledger, a reference patch, a repair hint, or hidden
acceptance information.

## Prospective lifecycle

1. `CONF-00`: design freeze only.
2. Implement and zero-model qualify the frozen support generators and common
   execution path; bind exact bytes and environment.
3. Obtain a separate authorization and run the independent calibration pool.
4. Freeze calibration evidence, template classifications, admission thresholds,
   independently justified meaningful-effect boundary, exact primary test,
   formal sample size, and formal generation specification.
5. Generate and freeze untouched formal tasks only after step 4.
6. Qualify formal artifacts mechanically without model calls.
7. Obtain a separate formal-execution authorization.
8. Execute the complete frozen schedule once and analyze every admitted task.

Any failure at a gate produces a specific HOLD. It does not authorize threshold
relaxation, task replacement, treatment repair, or a rescue experiment.

## Decision boundary

The primary result concerns the bottleneck-alignment component of T4 only.
Even a positive interaction does not establish T4 as a universal law, prove
that every aligned support mechanism is useful, or identify the repair-
opportunity component independently. A failed primary boundary yields
`T4_ACTIVE_BOTTLENECK_ALIGNMENT_NOT_SUPPORTED_BY_FORMAL_STUDY`.
