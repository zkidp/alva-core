# VNext-03C — Recovery Interaction Attribution

Classification: **developmental mechanism attribution**, hypothesis motivated
by the same S06/S07 development trajectories; not independent confirmation.

## Fixed question and population

Does allowing continuation after the first recovery response improve final
joint-intent correctness relative to stopping after that response? All 18
existing S06/S07 tasks, three existing interleaving labels each: 54 paired
recovery cases, 108 new recovery episodes. Do not regenerate either initial
writer or choose cases using any new outcome.

Use OLD core `d95b0b97b8817517a8eb60cdab945aa0ff070f4e` and its previously pinned
binary. Use only OLD initial histories/proposals. For each case reuse the first
writer's sealed proposal as current state and the stale writer's full initial
history, own assignment and remaining budget. Both arms receive exactly the
same bytes; no hidden oracle or other writer assignment is added. Host-side
I1/I2 evaluation occurs only after the episode, never as agent feedback.

## Arms and identity

- SINGLE executes every tool call in provider response 1, then stops recovery.
- ITERATIVE continues with tool results until finish, no-tool completion or
  exhaustion. It does not stop on compiler PASS.

Only the response limit changes. Both arms use the original VNext-03 OLD
recovery prompt verbatim, inherited common system instructions, identical five
tools (inspect_project, apply_text_patch, check_project, commit, finish), Luna
with high reasoning, identical original history and token allowances. No
RecoveryContext tools, obligation registration or new target rebinding.

Both arms start with the same full request-body SHA256. A pair-derived cache
identity is shared; distinct episode IDs remain host-side only. Execute each
pair sequentially using the SAME absolute working-project path to avoid
arm-specific compiler-path leakage, restoring the sealed source between arms
and archiving each final project. Cases run with concurrency four. Case order
is sorted candidate/interleaving; arm-first order alternates by case ordinal
(27 pairs each way), fixed before requests. Provider cache/order effects remain
a cost caveat; first response samples are separate calls, not shared completions.

## Budget and stopping

Each arm receives 120,000 total and 32,768 output tokens minus the stale actor's
sealed initial usage; 1,200 seconds recovery wall time. Request cap follows
remaining total/output tokens and the inherited 16-token provider minimum.
Reasoning is included in output; cached tokens in input. No new model metadata
or exploratory calls. Estimated aggregate safety ceiling is $50 using the
inherited rate card, not a statement about current pricing or an invoice.

Every logical request gets exactly one transport attempt. Preserve pending
marker, exact request body, raw response and completed manifest. Any HTTP/model
contract failure or ambiguous transport failure stops new requests, retaining
all evidence. No retries, preferred replacements or policy changes after seeing
outcomes. Completed episodes can be reused; unsealed started episodes cause HOLD
rather than automatic rerun. An in-flight request may return after the wall
limit; its consumption is retained, with the limit checked before each next call.

## Endpoints

Primary: final conjunction of I1, I2, COMPILER, STRUCTURAL and BEHAVIORAL under
the unchanged SS3 R1 host verifier. Report both arm counts and task-paired mean
scores across three schedules (18 task units); do not treat 54 schedules as
independent tasks or use confirmatory significance claims.

Secondary: recovery provider-response/request count, successful and rejected
patches, tool calls, tokens, wall time and budget exhaustion. First mutating
response ordinal means the first response containing a tool action that
actually changes the observed project tree hash. Also record first patch-attempt
ordinal separately. No mutation is null, not zero. A successful no-op patch
does not establish state mutation or intention preservation.

One-sided intention satisfaction = I1 XOR I2. Storage-level partial atomic
write is NOT_MEASURED. Model-facing edits/commit remain the inherited Python
public tool adapter with pinned compiler checks; this experiment does not
upgrade them to native authoritative-store transaction fidelity. STRUCTURAL
and BEHAVIORAL in this inherited evaluator derive from I1/I2 rather than new
independent oracle implementations. CONCURRENT uses the inherited integration
ordering, not an actual live race.

## Pre-call binding and reporting

Freeze the runner/tests/protocol, all packages and source hashes, exact binary,
core revision, 54 cases, arm order, per-case budgets, initial project hashes,
history/assignment hashes, model/tool/prompt contract and evaluator. Push this
small execution freeze before the first model call. Keep raw bodies, full
histories, patch contents and oracle contents in ignored private-run only.
Preserve all completed outcomes and actual attempts. No changes to V2, 03/03B,
core defaults, batch patch or fresh benchmarks. Subsequent product decisions
are reported, not silently implemented during this comparison.
