# VNext-03C: continuation restored both intentions in all 54 recovery cases

## Result and scope

**SINGLE: 0/54. ITERATIVE: 54/54.** The difference is supported by new paired
recovery calls with identical starting inputs, not just the saved-trajectory
truncation performed in 03B. The mean task-paired difference is +1.0 (+100
percentage points), averaging three schedules within each of 18 tasks.

This is **developmental mechanism attribution on a previously used task set**.
The hypothesis came from those tasks; no independent confirmatory claim or
significance test is made. The result favors Minimal Iterative Recovery as the
next product priority, with 02A telemetry retained and 02B assistance optional.
It does not establish that 02B has no value in other workloads.

Execution freeze: `96441509d92451dcc16d03443bf7d6c8d7bbc4ce`.
03B prerequisite: `708f2c6bbb946da25a42b64d2177d34bdda128d9`, pushed unchanged.
Pinned core: `d95b0b97b8817517a8eb60cdab945aa0ff070f4e` (OLD only).
Luna/high; 108 recovery episodes, zero newly generated initial writer sessions.
Recorded request window: 7 September 2026, 20:46:30–20:49:07 UTC
(8 September, 06:46:30–06:49:07 Australia/Brisbane).

## Identical boundary, different continuation limit

The primary endpoint is the conjunction of final I1, I2, COMPILER, STRUCTURAL
and BEHAVIORAL predicates from the frozen host-side SS3 R1 verifier. The 54
pairs reuse the same OLD writer proposals, concurrent/current source bytes,
original assignment, complete initial history, prompt, tools, compiler and
remaining token budgets. SINGLE stops after executing response 1's tools;
ITERATIVE continues until finish/no-tool completion/exhaustion.

All 54 pairs had **byte-identical first request bodies**, including the shared
pair cache identity; arm labels stayed outside model input. Both arms used the
same absolute project path, reset between episodes. Arm-first order was fixed
and balanced 27/27. No RecoveryContext was provided and no oracle output was
sent to the model. No source or policy was changed during execution.

| Recovery-stage quantity | SINGLE | ITERATIVE |
| --- | ---: | ---: |
| Episodes | 54 | 54 |
| Final joint-intent correct | 0/54 | 54/54 |
| Final compiler PASS | 54/54 | 54/54 |
| First response only inspect_project | 54/54 | 54/54 |
| First actual state mutation | None in 54 | Response 2 in 54 |
| Successful patches | 0 | 91 |
| Rejected patches | 0 | 0 |
| Tool calls / provider requests | 54 / 54 | 306 / 306 |
| Total tokens | 106,832 | 823,201 |
| Input tokens (cached included) | 104,758 | 796,121 |
| Output tokens (reasoning included) | 2,074 | 27,080 |
| Sum of episode wall seconds | 69.436 | 529.311 |
| Median episode wall seconds | 1.238 | 9.109 |
| Budget exhaustion | 0 | 0 |

The same first-response read-only pattern occurred under fresh calls in both
arms. Allowing a subsequent response let the agent use the inspection result
and mutate the project. This isolates the importance of continuation **under
the supplied re-inspect prompt and separate read/edit tools**. It is not a
claim that all conceivable single-response prompts or compound tools must fail.

ITERATIVE used four responses in one episode, five in 35, seven in 17 and eight
in one. It executed one successful patch in 36 cases, three in 17, and four in
one. Thus multiple responses are not synonymous with repeated rejected-patch
trial-and-error. Every successful path remained within the inherited public
tool adapter; batch patch was neither exposed nor needed for these paths.

## All family/schedule cells are retained

Each cell has nine paired tasks. No cases were removed because of ceiling,
floor, unexpected behavior or an unfavorable arm outcome.

| Family | Schedule | SINGLE correct | ITERATIVE correct | SINGLE tokens | ITERATIVE tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| S06 | CONCURRENT | 0/9 | 9/9 | 12,052 | 85,276 |
| S06 | W1_THEN_W2 | 0/9 | 9/9 | 12,037 | 82,831 |
| S06 | W2_THEN_W1 | 0/9 | 9/9 | 23,048 | 205,482 |
| S07 | CONCURRENT | 0/9 | 9/9 | 17,213 | 109,710 |
| S07 | W1_THEN_W2 | 0/9 | 9/9 | 16,569 | 107,942 |
| S07 | W2_THEN_W1 | 0/9 | 9/9 | 25,913 | 231,960 |

All 18 task-level paired scores are SINGLE=0 and ITERATIVE=1. The three
schedule observations are not treated as independent tasks. CONCURRENT retains
the inherited host integration ordering, not a newly instrumented live race.

## Actual expenditure and measurement boundaries

There were **360 new provider requests / 360 attempts**, all completed, no
superseded requests, transport retries, replacement episodes or metadata calls.
Total consumption was 930,033 tokens: 900,879 input and 29,154 output.
The 12,042 reasoning tokens are included in output, not added again.
The inherited rate-card estimate is **$0.11860236**, not a provider invoice or
a verification of current market pricing. These are incremental recovery costs;
the reused initial writer generation is excluded from both arms.

ITERATIVE consumes more than a procedure that stops before editing; this
comparison does not establish it as the globally cheapest recovery design.
Shared caching and arm ordering can affect cost. Wall sums are episode time,
not elapsed runtime: four case workers ran concurrently and the request window
spanned approximately 156.765 seconds.

`I1 XOR I2` is **one-sided intention satisfaction** (54 SINGLE, 0 ITERATIVE),
not storage-level partial atomic writes. Storage partial write is NOT_MEASURED.
The model-facing edits and commit use the inherited Python adapter and pinned
compiler; this result is not a new native authoritative-store safety proof.
The inherited STRUCTURAL/BEHAVIORAL fields derive from I1/I2; they should not
be described as new independent oracle implementations.

## Validation and reproducibility

Seven deterministic pre-call tests passed. After execution, a separate zero-call
audit reconstructed every provider request from the bound initial public
history, raw model output and recorded tool results; it also re-executed all
108 episodes from their original source boundary. All final state hashes and
complete verifier objects matched. All 360 responses have distinct new IDs,
with no reuse of any previous VNext-03 response ID. All 1,980 private evidence
file hashes were checked. See [REPLAY-VALIDATION.json](REPLAY-VALIDATION.json).

The first invocation stopped before credentials/network access because the
local clone lacked the new branch's remote-tracking ref. Fetching that exact
ref resolved the preflight; no frozen code was changed and no provider attempt
was made in that invocation. There was no model-execution incident.

Recompute the result with `run.py aggregate`, then run
`analysis/verify_execution.py <pinned-OLD-alva.exe>`; neither command calls a
model. [RESULT.json](RESULT.json) contains every episode and task-paired score;
[EVIDENCE-HASHES.json](EVIDENCE-HASHES.json) binds the ignored raw evidence.
The source/input freeze remains unchanged at its original hash.

## Product decision, not a new implementation

Recommended priority: **ordinary iterative recovery first**, typed events as
the observability foundation, RecoveryContext/rebinding as optional assistance.
Retain the stale checks; do not confuse a successful action or compiler check
with restored task intentions. This comparison changes no core defaults or API.

VNext-03C execution and validation: CLOSED / PASS (developmental only).
02B: IMPLEMENTED / OPTIONAL / incremental effectiveness NOT DEMONSTRATED.
Batch patch: DEFERRED. Fresh independent validation: NOT_STARTED.
Confirmatory effectiveness study: NOT_AUTHORIZED.
V2 formal evidence, 03 and 03B remain frozen and are not replaced by this result.
