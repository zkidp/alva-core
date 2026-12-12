# P3-04 — Cross-Study Behavioral Closure Synthesis

Program disposition: **TRANSACTIONAL_SUBSTRATE_AGENT_UTILITY_NOT_ESTABLISHED**

Research decision: **DESIGN_COMPACT_BEHAVIORAL_CLOSURE_FEEDBACK_AS_NEW_HYPOTHESIS**

This is a zero-model, cross-study descriptive synthesis. Study boundaries remain explicit; counts below are not a formal pooled effect sample.

## Closure accounting

Across the bounded study inventories, 22 runs ended before construction closure, 24 ended check-valid but task-failing, and 14 reached task PASS. The two failure modes are both material; post-construction behavioral failure is slightly more frequent but not dominant.

The host-grounded taxonomy contains 24 check-valid/task-failing trajectories. Behavioral task-failure feedback was delivered during 14; 10 stopped without such feedback. All 14 feedback-visible cases made later source edits but still failed final acceptance. Their post-feedback generation headroom ranged from 2 to 13 requests (median 9); only 4/14 had at most five requests, so late budget pressure is not a complete explanation.

P3-01 supplies the strongest commit-vs-task separation: five atomic commits passed commit-time checks, while three belonged to runs that still failed final task acceptance. P3-03 adds nine final authoritative, check-valid, regression-passing, task-failing trajectories; all three S1 automatic replays were mechanically successful.

## Five synthesis questions

1. **Before or after construction?** Both: 22 construction failures versus 24 check-valid behavioral failures across separately bounded inventories.
2. **How many valid states still failed behaviorally?** 24; P3-01 specifically had 3/5 successful-commit runs end task-failing.
3. **Was behavioral feedback visible?** Yes in 14/24 selected trajectories; no in 10/24.
4. **Was there repair headroom?** It ranged from 2 to 13 requests after first observed failure (median 9); all feedback-visible cases attempted edits, but none closed behaviorally.
5. **Repeated pattern?** Yes: partial requirement closure—especially invalid/edge, legacy/state, cross-module, and configuration cases—recurred after compiler or transaction closure, alongside a distinct no-feedback subset.

## Repeated mechanical patterns

- Invalid, legacy, state-transition, cross-module, and configuration-propagation acceptance rows remain open after compilation succeeds.
- Host-owned task feedback is often absent before stop; when present, later edits do not reliably close all failed rows.
- Request/token termination repeatedly bounds the remaining behavioral repair window.
- Atomic or check-valid publication is not equivalent to task completion.

## Decision

A compact behavioral-closure feedback mechanism is warranted only as a **new hypothesis**. The evidence repeats across independent task families after compiler or transaction safety closure, but it does not identify a proven causal mechanism or authorize execution. No treatment experiment, replication, language comparison, Core change, or significance test was performed.
