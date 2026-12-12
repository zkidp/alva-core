# Additive operational review 01

The original scientific freeze remains commit
`8d4bc120e65081aef951261c85fe790c642afc0f`, SHA256
`98436f11d16e2362a1165a36f0cc53d1c4dc240d0b54ca03d67ad401da9f776f`.
This is not a new scientific freeze or a treatment amendment.

After connectivity returned, the original process had exited. Slots 001–012
were terminal; 013 was INFRA_INVALID; 014–096 were not started. All 13 NAS
archives passed byte/hash verification. No scientific outcomes were inspected.
The host had not rebooted. Slot 013 failed while downloading a frozen Docker
layer: TCP read timeout. No provider request, response, action or trajectory
was generated. Missing usage remains missing, not zero.

The exact local and NAS manifest SHA256 for 013 is
`e4f2846c9665592689075b4adf160b4a9d9c1bf778b5f12ebeeb091bdf511b10`.
It contains only RESULT.json, disk-samples.json, image-pull.txt and slot.json.
The infrastructure probe subsequently pulled the identical frozen image digest
`sha256:9a59520a1e6af73e6e440228774e44d00471efe1f65e1edaf7987a144510843d`
successfully. This probe was not a model/session retry.

Disposition: preserve 013 as INFRA_INVALID, never replace or retry it. Resume
only untouched 014–096 in their frozen order. Therefore 96 scheduled slots
remain, with at most 95 generated sessions. Final missing-pair handling remains
the frozen analysis contract; do not impute a model failure or success.

The additive supervisor explicitly reviews only this exact archive, checks
all prior archives before any new call, retains the exclusive process lock,
and invokes unchanged frozen run_slot and validate_freeze. New infra failures
stop the wave. Incomplete local state, unknown infra records, altered archives,
or trajectory files in 013 fail closed. No budgets, prompts, model adapters,
renderers, analysis, evaluators, task membership or scientific inputs change.
