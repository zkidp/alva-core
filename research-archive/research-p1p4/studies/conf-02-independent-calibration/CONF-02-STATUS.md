# CONF-02 — Independent Calibration Execution

## Final state

`HOLD_CONF_02_PREFLIGHT`

- Research execution start: `b163d27ce865269179957719e395fbd6fb4a4e4d`
- CONF-01: `CONF_01_CALIBRATION_READINESS_FROZEN_PASS`
- Provider requests: `0`
- Model generation calls: `0`
- Calibration slots started: `0 / 480`
- Calibration slots disposed: `0 / 480`
- Formal tasks generated: `0`
- Formal executions: `0`

## Passed bindings

The frozen research HEAD, CONF-01 status, calibration and reserved-formal
namespaces, all seven implementation Git-blob SHA-256 values, the 480-slot
schedule, the private aggregate-manifest commitment, all eight reconstructed
private package/component hashes, the 17/17 support qualification, and the
exact-test validation record were verified before any provider request.

The designated Linux host also contains an executable with SHA-256
`d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad`
and version `alva 0.14.1-preview.2`.

## Blocking preflight finding

CONF-01 does not freeze a complete executable calibration contract. In
particular, it contains no model request builder or system/task envelope, no
model-visible tool schema and dispatcher, no fresh-workspace/session runner,
no executable `conf-public-verify`, and no executable post-terminal hidden
acceptance/regression scorer. The generated `public_verifier`,
`hidden_acceptance`, `reference`, and `regression` components are JSON
descriptors or commitments rather than executable predicates. The common-path
implementation is a host-state helper and does not define these missing
provider and task-execution surfaces.

CONF-01 also does not freeze the method used to determine the next Responses
request's input-token charge before submission, which is required to enforce
its strict all-in token-admission rule prospectively.

Creating any of these execution-defining surfaces in CONF-02 would determine
the information shown to the model, tool capability, support delivery path,
termination behavior, or task-scoring semantics after the readiness freeze.
That would exceed the present authorization and would make the 480 outcomes
dependent on newly chosen, unfrozen behavior.

## Required resolution

No calibration outcome may be generated from the current freeze. A separate
prospective amendment must freeze and zero-model qualify the missing common
execution contract while leaving CONF-00 and CONF-01 append-only. It must be
reviewed before a new calibration-execution authorization is issued.

No threshold, `delta_I`, formal sample size, or formal task decision was made.
