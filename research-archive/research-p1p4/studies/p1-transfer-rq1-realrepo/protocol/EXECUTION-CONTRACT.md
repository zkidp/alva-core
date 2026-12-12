# Development execution contract

Pinned upstream `DefaultAgent.run/step/query/execute_actions` controls the agent
loop. Thin provider and environment adapters add transport, archive, independent
resource admission and observation rendering. No task facts are derived from
qualification patches. The upstream SWE-bench system and instance templates are
identical across arms. Source, images, shell tools and timeout policy are common.

Both models use high reasoning. OpenAI uses Responses with stateless output-item
continuation and encrypted reasoning content where provided. DeepSeek uses its
Chat Completions endpoint with thinking enabled and preserves returned
reasoning_content in tool continuations. These provider syntax differences are
held constant within each model. Credentials use distinct environment names,
never request JSON or forwarded container environment.

Development limits proposed for formal binding: 30 generation requests, 100
shell calls, 240,000 reported total tokens, 8,192 maximum output tokens per
request, 1 MiB serialized request bytes, 1,800 seconds agent wall time,
180 seconds request timeout, 60 seconds shell timeout. Official evaluator gets
1,800 seconds test timeout and a separately bounded host invocation. Scientific
admission is disabled until the single formal freeze is implemented and passes.

Request admission tests cumulative reported total tokens before sending the
next request. It does not predict or reserve the next input cost: an admitted
request can cross the cap. This limitation is common to both arms and explicitly
reported. Complete actions from that response drain within tool and wall gates;
usage is never reset or discounted for cache. Missing usage fails closed.

No automatic transport retry. Every request is archived before network send;
raw response bytes are archived before parsing. Incomplete response means no
actions dispatch. Duplicate/missing action IDs terminate the episode without
re-execution. Ordinary tool failures return through the upstream error flow.
Provider/usage infrastructure errors retain the trajectory and stop the wave.
Ordinary malformed final patches are recorded as patch application failures,
not relabeled as a common evaluator defect.

Each slot gets a fresh official instance container and an explicit reset to the
dataset base commit. No archive, reference patch, evaluator, host directory or
API credential is mounted. The agent's submitted patch is authoritative when
it uses upstream submission; a budget/model stop extracts the current diff
against the initial base. Both extracted diff and submitted patch are archived.

Local evidence is copied to NAS only after terminalization. Every file is
manifested and the destination's size and SHA256 rechecked. No sole evidence
copy is deleted. Cleanup removes only the exact image newly acquired by the
current slot, without force or global prune. Docker data remains local.
Per-slot free/used disk samples are recorded every five seconds; report sampled
extrema as sampled, not exact continuous peaks. New slots require 20 GiB free.
The formal loop pauses before creating a new slot if this reserve is unavailable.
An exclusive host process lock prevents concurrent launches. Restarting the
unchanged frozen runner can skip only fully hash-verified, already-terminal
archives; it never regenerates them. Existing incomplete or infrastructure-invalid
slots require additive review and are not blindly retried.

The smoke schedule contains eight NON_SCIENTIFIC_DEVELOPMENT sessions on two
permanently excluded tasks, using both models and both arms. Synthetic provider
tests are labeled separately and contain no provider API calls. Smoke outcomes
may diagnose infrastructure, not tune Compact for task performance.
