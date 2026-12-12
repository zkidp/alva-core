# VNext-04B: optional historical boundary information

Classification: fresh independent **developmental** validation, not confirmatory
effectiveness evidence. This package freezes actual inputs and zero-model
qualification only. MODEL CALLS EXECUTED = 0. MODEL EXECUTION = NOT_STARTED.

## Frozen treatment

Both arms use core `6dfddceed84f5024d546f07c2f462557ecbb9360` and its canonical
04A MinimalIterativeRecovery helper. M receives only the minimal iterative loop.
M+Csnap additionally discovers `read_boundary_recovery_snapshot`, a host-owned,
optional, read-only, SHA-checked **historical native RecoveryContext**. It is not
the native live inspector. Neither arm may call `begin_recovery` or register new
obligations. The core and 04A helper are unchanged.

Before the first mutation, the construction host registers exactly the public
writer obligation strings, identically for both arms. Following an actual stale
commit rejection, it captures the unmodified native response **before abort**.
The snapshot is immutable. Each optional read checks its externally frozen hash
and the current authoritative revision against the captured revision. Changed
authority fails closed; there is no refresh. Private staging can change while
authority remains the same: the result remains explicitly historical, never an
assertion about that staging. After commit the episode stops.

Native registration and capture are common zero-model setup, not treatment-arm
agent actions. Snapshot contents are never included in M's messages. M+Csnap can
ignore the tool. Both receive identical common messages; the additional tool
schema is the sole initial-request difference. Snapshot return bytes and tool
schema cost are part of the treatment, not adjusted away.

## Population and boundaries

Exactly 48 new requirements-defined tasks: eight per family. F1 local stale edit;
F2 rename plus independent behavior edit; F3 signature evolution and caller
behavior; F4 cross-module API evolution and dependent edit; F5 multiple public
obligations; F6 recovery-unnecessary serial controls. The eight construction
shapes vary call depth, fan-out, branches and entry points, not just identifiers
and literals. They are bounded arithmetic maintenance projects, **not** a sample
of arbitrary real repositories or long-session forgetting scenarios.

No old task, result, model trajectory, or observed arm outcome is an input to the
generator. All 48 tasks and both directions remain in the population. Draft
syntax/tooling preflight is documented separately; no model-driven selection,
candidate replacement or outcome-dependent exclusion occurred. The operative
universe hash was recorded before full qualification.

Each task has A_THEN_B and B_THEN_A directions: 96 matched cases. In F1–F5 both
writers begin at P0, register obligations, stage actual semantic operations, and
pass transaction check. The designated winner commits; the other commit is
actually rejected stale, without changing authority. All concurrent AIR comes
from native operations, including rename and add_param, not reparsed final
source. P0, current AIR, native operations/history, rejection, identities and
snapshot are physically stored and hashed.

In F6 the second writer starts **after** the first commits. Its valid proposal
is staged but not committed at the continuation boundary. There is no rejection,
restart or snapshot. These are 16 serial continuation controls, not recovery
episodes. M+Csnap still sees the optional tool schema; a call returns
HOST_NO_STALE_BOUNDARY_SNAPSHOT. This measures unnecessary discovery/read burden.

Planned execution: 80 stale cases + 16 controls, two arms = **192 episodes**
(160 recovery continuations + 32 control continuations). No initial writer
trajectory is model-generated: all are labelled SCRIPTED_ZERO_MODEL_NATIVE_OPERATIONS.
The original public requirements for both writers and the active assignment are
included identically in both arms. Future inference is conditional on these
scripted, locally valid proposals; it does not measure initial agent planning.

The exact schedule is saved before qualification: task ID order, A_THEN_B then
B_THEN_A; M first in the first direction, M+Csnap first in the reverse direction.
Execute sequentially (case concurrency 1) to avoid timing/resource interference.
Each arm restores the same frozen current AIR into its own scratch directory.
The common history includes the actual completed 04A restart. Restoration opens
a transaction on that authority; it does not recreate a live historical session
or pretend a second stale occurred. Controls replay the stored native proposal
operations on the serial authority. No writes may target frozen input paths.

## Actual tool and request surfaces

Each saved input-M.json/input-M_Csnap.json is a complete initial chat request:
model, reasoning, completion limit, common messages and exact function schemas.
There are no task/body placeholders. Native descriptors are captured from the
pinned binary; the schema adapter is frozen. Session dispatch owns scratch paths
and refuses unlisted tools, including source patching, live context inspection,
registration and begin_recovery. This study uses native AEP over persistent CLI
JSON-lines, not a second MCP transaction implementation.

The initial history retains historical real construction paths; these are not
model-controlled filesystem grants. The model can only use the allowlisted
semantic tools on the session-owned scratch transaction. Final evaluator specs,
reference programs and witness plans are host-only and never delivered as hints.

Frozen intended model: gpt-5.6-luna, reasoning high (same labels as 03C; no
provider availability or model identity was probed). Per episode remaining
budget at the continuation boundary: 32 provider attempts, 128 tool calls,
120,000 total tokens, 32,768 output tokens, 900 seconds. First request completion
cap 8,192; subsequent caps are the minimum of 8,192 and remaining output/total
budget. No parallel tool calls, budget reset, automatic retry or replacement.
Native setup before the first request is zero-model and outside these remaining
budgets; count its operations separately. Later host automatic restarts consume
three tool calls. Model-requested snapshot reads count as tool calls.

Unknown provider usage stops the episode rather than being recorded as zero.
An attempt reaching the request limit can finish its already received actions
within the other limits, but no next request starts. All attempts and failed
paths are retained. A provider transport is deliberately not invoked or added by
this freeze work; later authorization must meter attempts and preserve these
request bytes/budgets rather than reinterpret them.

## Outcomes and measurement

Primary: final authoritative state satisfies both host-side obligation checks,
the native compiler/project check, structural requirements, and the independent
bounded behavioral evaluator. Commit success and recovery action success never
imply verified task success. Verification remains UNKNOWN until a separate
host callback reports PASSED/FAILED/UNKNOWN; model output cannot set it.

The independent evaluator reads authoritative AIR view and prewritten numerical,
name and arity requirements, not construction actions/reference differences.
Its supported arithmetic/call/branch subset fails closed on unsupported syntax.
Native Rust code generation and execution cross-check all 96 reference states
against the same numeric examples, separately from the Python interpreter.
This establishes executable tests, not a complete mechanical proof of intent.
Deterministic witnesses establish a public operation path (at most 51 measured
host tool calls here), not that a model will discover it within 32 provider
requests. Provider turn count is not inferred from scripted operation count.

Per task, average the two direction-level binary outcomes, then compute paired
M+Csnap minus M differences across 48 tasks. Report the full paired table, each
family (8 tasks), and recovery-only/control strata separately. Directions are
repeated observations, not 96 independent tasks. No new confirmatory p-value or
equivalence threshold is introduced.

Secondary definitions:

- Adoption: at least one successful snapshot read / 80 eligible stale episodes
  in M+Csnap; also report attempted reads across all 96 M+Csnap episodes.
- Viewed but not used: cognitive use is **NOT_IDENTIFIABLE**. Report the explicit
  proxy “successful read with no later accepted mutation before stop” and, if
  desired, literal returned target-ID/name reuse in later arguments. Neither
  proves understanding or causal use/non-use.
- Rebinding availability: actual non-null current target and native rebinding
  category; separately report signature facts in the bounded delta, because
  the registered target need not itself have changed signature.
- Turns/first mutation ordinal: provider response ordinal at continuation;
  first accepted staged mutation is separate from first attempted mutation.
- Mutation acceptance/rejection: typed native execution projection states;
  schema/parameter failures are reported separately, never silently dropped.
- Recovery cycles: automatic host restarts after a confirmed native conflict;
  initial recovery is one for F1–F5, zero for F6. Stale rejections are counted
  from native errors, not guessed from model prose.
- Provider attempts, input/output/total tokens, elapsed wall time, budget stop
  reason, and final failures per obligation retain episode and task links.
- One-sided intention loss is XOR of the two obligation outcomes. Storage-level
  partial writes are **not inferred** from that value. This qualification tests
  unchanged authority on stale and a specific invalid-call rejection; it does
  not supply a new storage crash-atomicity experiment.

## Precommitted interpretation and limits

This tests optional **boundary snapshot information**, not full 02B lifecycle,
live context maintenance, generic merging, or long-running repeated rebinding.
It does not isolate snapshot reminder text from identity/delta facts; a future
plain-assignment-reminder ablation remains possible, not silently added here.

If M performs similarly and optional information adds cost without a consistent
paired benefit, retain the minimal default; a ceiling is not proof of equality.
If a repeatable pattern is concentrated in identity/multiple-obligation families,
consider conditional exposure, not universal default activation. If both fail,
inspect typed paths and action reachability first. These are qualitative product
decision branches, not invented statistical gates or numerical equivalence tests.

02A remains retained; 02B stays optional/experimental. Batch patch stays DEFERRED.
V2, 03/03B/03C, 04A, the paper, installed plugins and core remain unchanged.
No fresh confirmatory study, release rollout or model execution is authorized by
this freeze. Stop after validation, commit and push.
