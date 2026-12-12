# Incident 01 — frozen request/API incompatibility

Execution is **STARTED / HOLD / NOT_COMPLETED**, not a completed 04B study.

The exact frozen initial Chat Completions request bytes were sent in schedule
order. The API rejected the combination of `gpt-5.6-luna`, function tools and
`reasoning_effort=high` with HTTP 400. The actual server error states that this
combination requires Responses, or reasoning none on Chat Completions. Lowering
reasoning would violate the frozen treatment and was not attempted.

The executor initially retained each rejection as a real transport termination
and continued, as instructed. During inspection of the repeated responses the
deterministic request-contract defect was identified, and the single execution
process was stopped. Because the process continued while its outputs were being
inspected, 73 attempts had started: 72 complete HTTP 400 receipts, one pending
attempt interrupted before receipt. No model tool action was executed, and no
usable model response was received. The pending outcome is UNKNOWN, not assumed
rejected or unbilled. All usage remains unknown/null, not zero.

This is a delivery/packaging incompatibility, not evidence about task difficulty,
snapshot value, model ability, or the minimal recovery loop. Earlier local native
and Rust qualifications did not test provider acceptance and explicitly did not
claim to. Their original bytes and results remain untouched.

The private tree preserves the 72 original episode terminal/evaluator records,
including their boundary-state `joint_correctness=false`. Those booleans describe
untouched authoritative states after transport termination; they are not
relabelled, erased, or presented as M/M+Csnap model effectiveness outcomes.
All 48 task rows are present in TASK-PAIRED-STATUS.json, but paired means and
family/control comparisons are NOT_ESTIMABLE from this incomplete, no-response
execution. No p-value, zero-effect claim or winner is reported.

## What remains unchanged

- Core and all 20 original 04B freeze files.
- All 48 tasks, 96 boundaries, 80 historical snapshots and frozen budgets.
- Model and reasoning setting; optionality and read-only snapshot semantics.
- No retries, replacements, budget resets or new initial writer trajectories.

## Required repair decision

A Responses transport must change the HTTP envelope and wire hash, even if it
copies every frozen prompt string/tool declaration without changing semantics.
That is incompatible with the current exact-byte transport promise. No silent
Chat-to-Responses conversion has been made. Continuing requires an explicit
wire-format amendment and disposition for the 73 retained attempts, especially
the one unknown provider outcome. Already valid completed episodes would not be
rerun; none yielded a usable model response in this incident.

Raw private evidence is sealed locally in VNEXT-04B-EXECUTION-INCIDENT-01.zip.
Git carries hashes, the full task status table and incident summaries only.
