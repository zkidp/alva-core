# SS1 Telemetry Schema

## Accounting identity

For each session, record provider-returned usage and locally observed events:

```text
T_primary = provider_total_tokens

T_input_accounted = T_instruction + T_tool_schema + T_observation
                    + T_diagnostic + T_action_echo + T_other_input
```

`T_primary` is the co-primary quantity. The provider adapter must freeze whether
reasoning is included in output or total. `reasoning_tokens` is normally a
reported subset/detail and is never added again to `provider_total_tokens`.
Only when the provider exposes no total may the adapter construct one from
documented mutually exclusive fields. The component decomposition is a
mechanism analysis and must reconcile without overlap. Components are not
estimated from UTF-8 wire bytes.

## Required session record

```json
{
  "study_id": "SS1",
  "session_id": "opaque",
  "task_id": "SS1-T000",
  "stratum": "cross_module",
  "arm": "MASKED_ARM_ID",
  "replicate": 1,
  "schedule_position": 1,
  "model_snapshot": "provider/model-version",
  "binary_sha256": "hex",
  "tool_surface_sha256": "hex",
  "prompt_sha256": "hex",
  "fixture_sha256": "hex",
  "verifier_sha256": "hex",
  "terminal_disposition": "COMPLETED",
  "verifier_pass": true,
  "usage": {
    "input_tokens": 0,
    "cached_input_tokens": 0,
    "non_cached_input_tokens": 0,
    "output_tokens": 0,
    "reasoning_tokens": 0,
    "provider_total_tokens": 0,
    "total_construction": "PROVIDER_REPORTED",
    "reasoning_relationship": "SUBSET_OF_OUTPUT",
    "provider_usage_raw_sha256": "hex"
  },
  "events": {
    "model_turns": 0,
    "tool_calls": 0,
    "failed_or_rejected_tool_calls": 0,
    "check_calls": 0,
    "wall_clock_ms": 0
  },
  "components": {
    "instruction_tokens": 0,
    "tool_schema_tokens": 0,
    "observation_tokens": 0,
    "diagnostic_tokens": 0,
    "action_echo_tokens": 0,
    "other_input_tokens": 0,
    "repeated_input_tokens": 0
  }
}
```

## Component rules

- `instruction`: immutable system, study, and task instruction tokens.
- `tool_schema`: tool names/descriptions/input schemas sent to the model.
- `observation`: non-diagnostic tool results and environment observations.
- `diagnostic`: compiler/check/verifier diagnostics returned during execution.
- `action_echo`: assistant tool-call arguments resent in subsequent API input.
- `reasoning`: provider-reported reasoning tokens only.
- `repeated`: tokens in canonicalized information atoms already supplied in an
  earlier request and resent in a later request. It is a tagged subset, not an
  additive term in `T_total_api`.

Repeated atoms are detected by stable canonical atom IDs emitted by the study
adapter. Exact token spans are counted with the frozen provider tokenizer when
available. If the tokenizer cannot reproduce provider accounting, repeated
atom count and bytes remain secondary and are not labelled API tokens.

## Reconciliation gates

- usage values must come from saved provider responses;
- all nonnegative fields must parse as integers;
- cached input cannot exceed input;
- the adapter must declare which fields are mutually exclusive and which are
  subsets; reasoning may never be added to output/total when declared a subset;
- provider-reported total is preserved exactly alongside the raw usage hash;
- session identity and all artifact hashes must be unique and schedule-bound;
- reruns cannot overwrite earlier evidence;
- unknown usage schema or missing co-primary fields causes HOLD.
