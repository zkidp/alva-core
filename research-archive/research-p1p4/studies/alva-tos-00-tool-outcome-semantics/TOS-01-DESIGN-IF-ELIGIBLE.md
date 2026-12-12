# TOS-01 prospective design — not executed

Eligibility follows from the TOS-00 gap disposition. TOS-01 would isolate result semantics in a high-fidelity structured editor adapter.

Use the same operation, resulting state, capabilities, model-visible task facts, model, budget, and schedule. The coarse arm exposes ordinary success/error plus text. The typed arm additionally exposes exactly one of `APPLIED`, `ALREADY_SATISFIED`, `UNRESOLVED`, `REJECTED`, or `INFRA_ERROR`, derived only from the submitted edit and public state. Neither arm receives task-level correctness or hidden evaluator information.

Predeclare cases containing already-satisfied, unresolved, conflict, partial multi-edit, and stale-version boundaries. Primary outcomes should be correct next-action allocation and unnecessary repeated mutation attempts; task correctness and cost are secondary. Include counterfactual-equivalent tool states, preserve all runs, and treat non-use of typed fields as a treatment-fidelity outcome.

Before any model call, freeze the adapter, exact result bytes, state transitions, task population, thresholds, evaluator, schedule, and power rationale. TOS-00 does not authorize or execute this study.
