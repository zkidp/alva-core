# CONF-02R4

`HOLD_CONF_02R4_PREFLIGHT`

Execution instruction requires `MODEL_RESPONSE_INCOMPLETE_<reason>`. At the
authorized start commit, both the IR07 mapping and production runner retain the
generic `MODEL_RESPONSE_INCOMPLETE`; the reason is a separate lifecycle field.
The frozen bytes cannot produce the requested reason-suffixed terminal without
a change. Preflight therefore stopped under the instruction's no-in-place-repair
rule, before credential access, provider calls or slot 001.

This is a terminal representation conflict, not evidence of a scientific or
provider failure. IR07's ordinary-noncompletion classification and partial-output
suppression are not disputed. The earlier completion report did not identify
this mismatch with the subsequent execution instruction.

All 480 slots are not started. Generation and input-token calls, tokens, retries,
scientifically evaluable slots and infrastructure-invalid slots are all zero.
Private-package bytes, server runtime/environment and credential availability
were not revalidated after the stop. Locally frozen implementation/artifact
hashes, the execution-spec SHA and the schedule are checked in the preflight
record. No historical evidence, V4 pool, Core or manuscript was changed.

The empty downstream records explicitly denote unexecuted/underived work; they
are not a calibration result or a CONF-03 input freeze. Clarification of the
operative terminal representation is needed before execution can proceed.

Offline preflight: `python studies/conf-02r4-independent-calibration-v4/preflight.py`.
The writer uses exclusive creation and refuses to overwrite its evidence files.
