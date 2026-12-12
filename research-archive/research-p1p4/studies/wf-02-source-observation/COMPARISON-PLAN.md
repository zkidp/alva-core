# WF-02 — source editing with optional semantic observation

## Status and question

Execution authorized by the current user instruction, only after preparation
commits are pushed and clean. At this plan revision no comparison request has
been made. Actual binding and 12 fixed positions are in EXECUTION-CONFIG.json. Current
Codex participated in engineering, requirements and test creation; not zero-model
development. WF-01 is entry calibration, not an independent effectiveness sample.
Question: does optional current-source semantic observation help ordinary source
maintenance, accounting for its parsing, host, interaction and setup costs?

T = ordinary read/search/exact text editor + ALVA check/build + same acceptance.
T+V = identical common tools plus optional read-only observe. No semantic mutation,
transactional text, AIR commit, ledger, RecoveryContext or hidden reference plan.
Only evaluate this tool combination, not "full ALVA" or superiority.

## Inputs fixed after requirements and acceptance

Use the three IDs and public requirements in TASKS.md, each on the same WF-01
source snapshot, independently. INPUTS.json binds those requirements, acceptance
and tool bytes. All three are retained regardless of outcome; no replacement or
filter based on arm success. There is no task solution in this preparation.

Future provisioning: export examples/build_system from the pinned Git commit
(canonical Git blob bytes, not platform newline conversion) into a fresh source
directory per task/arm. Add TASKS.md and a read-only visible copy of acceptance.py
as `tests/wf02_acceptance.py`; give both arms identical copies. The host executes
the external trusted acceptance, not the editable workspace copy. Provision only
the selected task ID plus shared rules in the initial prompt; the task document
and test code remain equally readable. No P2 trajectories, answers, large wrapper
history or reference packages. Record equal initial source revisions for each
pair before any authoring. Do not reuse calibration's edited temporary files.

## Common run requirements

- Fresh independent sessions and clean workspaces. No cross-arm solutions or
  transcripts. Same exact model/version/provider, reasoning setting, system
  prompt, tool-output policy, editor, Linux host resources and compiler hash.
- Actual model/provider: gpt-5.6-luna / high, OpenAI Responses endpoint
  https://api.openai.com/v1/responses. Prior approved Luna credential is read only
  at execution and never logged. A non-inference model metadata GET returned
  HTTP 200 with model id gpt-5.6-luna before commitment; no generation probe.
- Limits: 40 requests, 120 tool calls, 2700 maintenance seconds per run; each
  request timeout 180s, output <=8192 tokens, serialized request <=131072 bytes.
  Admission requires prior actual total tokens + request JSON UTF8 bytes +1024
  overhead reserve +8192 output reserve <=240000. This explicitly uses a byte
  proxy to reserve next input, not a claim bytes are provider tokens or a proven
  strict realized cap. Actual overruns are retained. Missing/inconsistent usage
  stops the wave; cached/reasoning tokens are not added twice to total.
- Request admission and legal returned-action delivery must be separate; any
  actual run preserves full Responses output/encrypted reasoning items and
  function call IDs, with no provider retries. Tools run serially; no bypass shell in either
  arm. Both receive bounded outputs and can narrow queries. Host-owned test
  command and compiler timeouts are the same (180s; observation 120s).
- Fixed sequential schedule: R1 task1 T/T+V, task2 T+V/T, task3 T/T+V;
  R2 task1 T+V/T, task2 T/T+V, task3 T+V/T. Exactly 12 positions, 6 prearranged
  pairs, 3 tasks. Repeats are not new independent tasks. Each request history
  starts fresh with no solution/calibration history. No replacement or restart.
- Completion: explicit finish or a completed model response with no tool call.
  Incomplete responses, caps and ordinary failures end the run and are retained.
  A provider/usage or host acceptance infrastructure HOLD stops the wave;
  untouched schedule positions are reported NOT_STARTED, not silently filled.
  Final independent verification also runs on unfinished work; completion
  declaration is not correctness. Tool/acceptance changes after first request
  are prohibited. Maximum 12 runs, no additional tests with the model.
- At exit, regardless of agent declaration, run unchanged B1–B11, WF-01 config
  acceptance and the selected W02 acceptance externally against the final build.
  A task passes only when all required behavior and regressions pass. Preserve
  failures, timeouts and unfinished tasks in the denominator.

## Measurements

Before editing, ask for a short impact assessment: model/construction sites,
cache/output identity, persistence, callers/propagation, behaviors to preserve.
Save it before changes. Afterward compare assertions with actual diff and
behavioral acceptance: correct hits, omissions, unnecessary scope and repairs.
Do not count plausible prose as understanding; use descriptive adjudication,
not a post-hoc weighted score chosen to favor an arm.

Primary development readout: final behavior correct or not, and total costs per
task/arm. Show all three task pairs, not only pooled pass rates. Cost includes
provider input/cached/output/total tokens, billed cost from actual provider
pricing, maintenance wall time, host/child CPU, ordinary edit calls, rejected
calls, builds/tests and observation import/index time. Cached tokens are a
subset, not extra total tokens. Tool response bytes are not tokens.

Mechanism-only: observation use, observation type, stale refusals and timing
relative to edits. More adoption is not success. Keep ordinary text edits,
transactional text edits and semantic mutations separate; the latter two must
remain zero in this comparison.

Report first-time interface/compiler setup separately from each maintenance
run. The JSONL audit records startup and per-call CPU/wall time (including
parsing/indexing). Benchmark the same warm/cold Cargo cache policy for both
arms; do not charge a shared compiler build only to T+V. Current one-time
engineering effort has no complete timed trace and must not be given an
invented aggregate cost. This preparation cannot answer causal effectiveness.

## Known limits

Generated programs/Cargo run in per-run bubblewrap 0.9.0 filesystem and network
namespaces. Only own source/build directories, readonly trusted acceptance and
shared readonly toolchain are provisioned. Each Cargo registry is cloned from
the same warm registry; compiled target outputs are fresh. Other run directories,
credentials and host research history are absent. Trusted compiler semantic
inspection imports a temporary source copy and executes no candidate program.
Use single writers; revision pre/post checks are not a multi-writer CAS.
The runtime tests exercise actual CLI observations and ordinary edits. The new
task acceptance scripts are executable and baseline-negative-tested, but no
completed task solutions exist here: later success-path execution remains to be
observed. This is stated rather than fabricating reference implementations.
No historical evidence, private paper, main branch or release is modified.

## Recording and evidence

Per-slot private directory contains original request JSON, raw response bytes,
provider wall/usage record, exact tool call/response with revision, initial impact
before first edit, final source, final build/test output and summary. HTTP errors
and usage uncertainty are preserved; no credential headers are stored. Public
results include per-run metrics/impact, artifact hashes and derived tables, not
raw provider reasoning. Full raw archive stays outside Git and Private papers.
Source/diagnostic/observation bytes count actual delivered envelopes, not tokens.
Host CPU/wall includes binary hash verification, parsing/indexing and subprocess
work; final independent acceptance time is reported separately. Source edits,
transactional text edits and semantic mutation are never pooled.

Protocol references for wire implementation:
https://developers.openai.com/api/docs/guides/function-calling and
https://developers.openai.com/api/reference/cli/resources/responses/methods/create.
