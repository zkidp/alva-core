# RR-01 Prospective Design (Not Executed)

Eligibility: RR-00 reached the bounded `RECOVERY_SEMANTICS_GAP_ESTABLISHED` gate. This design does not authorize execution.

## Question

Does intent-aligned recovery outcome reporting improve end-to-end restoration of joint explicit intentions when underlying recovery capabilities and task information are held constant?

## Arms

- `A0`: current recovery operation completion semantics.
- `A1`: identical recovery actions, state, tools, and information, but results use the RR-00 outcome contract and request-derived witnesses.

Both arms must share model, task population, budgets, schedules, concurrent perturbations, compiler/tests, and mutation authority. Hidden evaluators remain host-only. `A1` receives no obligation list, repair suggestion, reference-derived predicate, or additional mutation capability.

## Population and freeze

Use fresh held-out rename, signature, effect, already-satisfied, commuting, and genuine-conflict tasks. Pre-freeze public operation requests, witness generator, action reachability, schedules, evaluator, and handling of unsupported intent. Include cases where state changes but intent remains absent so the treatment cannot reduce to a hash check.

## Outcomes

Primary: final integrated state restores all explicit writer intentions and passes independent structural/behavioral evaluation.

Secondary: false-positive completion labels, recovery actions, requests/tools/tokens, already-satisfied detection, rejections, unknown/unsupported outcomes, and safety violations. Fewer false success labels alone is not utility success.

## Git arm decision

Do not add a Git arm to the first mechanism-isolation comparison: Git changes both capabilities and interaction surface. Preserve Git and SafeMerge as external comparators; consider a later practical-baseline study only after the A0/A1 contract effect is understood.

No model execution, pilot, power claim, or formal-study authorization occurs in RR-00.
