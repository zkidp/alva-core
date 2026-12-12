# Frozen Semantic Taxonomy

## Evidence status

- `DOCUMENTED`: an explicit public documentation claim.
- `IMPLEMENTED`: directly supported by inspected source at the bound revision.
- `INFERRED`: a bounded inference from control flow or composition; never reported as an explicit contract.
- `UNKNOWN`: available evidence cannot decide.
- `NOT_APPLICABLE`: the concept does not apply to the audited interface.

## Outcome fields

Each audited tool is coded for:

- `TRANSPORT_STATUS`: whether the protocol/request returned.
- `INVOCATION_STATUS`: whether tool implementation completed without an internal error.
- `STATE_CHANGE_STATUS`: whether changed versus unchanged state is explicitly reported.
- `POSTCONDITION_STATUS`: whether a machine-checkable postcondition derived from the submitted request is checked and reported.
- `ALREADY_SATISFIED_STATUS`: whether unchanged/already-satisfied is distinguished from unchanged/unresolved.
- `PARTIAL_STATUS`: whether partial application is expressible.
- `STALE_VERSION_STATUS`: whether the mutation is revision-bound and stale state is detected.
- `UNRESOLVED_STATUS`: whether normal executor completion with a false request postcondition is expressible.
- `TASK_STATUS`: whether local tool success is kept distinct from broader task success.

Every field is coded `YES`, `NO`, `UNKNOWN`, or `NOT_APPLICABLE`, with an evidence-status tag and exact source/documentation binding.

## Success levels

- `L0_TRANSPORT`: request or command completed at the transport boundary.
- `L1_EXECUTION`: tool ran without internal error.
- `L2_STATE`: expected state transition occurred.
- `L3_REQUEST`: explicit machine-checkable request postcondition holds.
- `L4_TASK`: broader task objective holds.

The coded level is the strongest level that the exposed success result itself establishes. No ordering is treated as universally preferable. `L4_TASK` requires access to the complete public task specification and validation; it is never inferred from a local edit or command result.

## Frozen classifications

`FALSE_REQUEST_SUCCESS` requires both: (1) the result exposed to the agent semantically represents success, and (2) the explicit machine-checkable postcondition derived solely from that submitted request is false in the resulting public state.

`OUTCOME_AMBIGUITY` applies when the exposed result cannot distinguish `NO_CHANGE_ALREADY_SATISFIED` from `NO_CHANGE_UNRESOLVED`. It is descriptive, not automatically a defect.

`STATE_CHANGE_SUCCESS_AMBIGUITY` applies when state changed, the request-derived postcondition is false, and the result protocol cannot express this distinction beyond ordinary success.

Fixtures must not use hidden/reference patches. Partial application means at least one requested component changed and at least one request-derived component remained false. Stale status requires an explicit revision/version precondition rather than an inference from timestamps or generic command failure.
