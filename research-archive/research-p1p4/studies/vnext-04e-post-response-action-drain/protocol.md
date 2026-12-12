# VNext-04E implementation boundary

## Changed rule

Before a provider request, apply the existing request, token, output, tool,
wall and transaction admission checks. After a completed response is received
and actual usage is recorded, drain its returned function calls in response
order without applying provider-request, total-token, or output-token counters
as a dispatch veto. Once the returned-action queue is drained, exhausted
provider/token budget prevents the next request.

## Preserved checks

- tool-call limit;
- wall and cancellation state;
- malformed arguments and tool allowlist;
- stale/authority and current recovery behavior;
- semantic validation and transaction safety;
- incomplete responses never dispatch calls.

Multiple calls form one returned-action batch. A conflict, malformed/forbidden
action, reached tool/wall/cancellation boundary, or workflow-terminating commit
stops remaining queued actions. No subsequent old-state action is blindly
executed.

## Telemetry

The result preserves separate events for response received, action received,
action dispatched, action withheld with reason, and next provider request
withheld with reason. A received call is never inferred to be dispatched.

## Exclusions

No core/AIR change, context compaction, RecoveryContext change, batch patch,
semantic merge, request-reservation change, model execution, or confirmatory
claim is part of 04E.
