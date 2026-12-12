# WP3 implementation and replay interface

This is an implementation note, not a replacement for WP3-REPORT.md or a claim
that the final Linux acceptance matrix has passed. No model has been called by
this implementation or its tests. Task contents, selection rules and thresholds
have not been changed.

## Entry points

All paths below are relative to this study. Add the exact evaluated alva-core
checkout to PYTHONPATH before importing runner modules. The compiler, Rust SDK,
registry, tokenizer, source snapshot, policy and prompt bytes are supplied by the
trusted controller and must be pinned before model runs.

* `runner/tool_schema.py` is the schema source. Running it writes
  `runner/TOOL-SCHEMAS.json`, with provider-compatible definitions for T0, T1 and N.
* `runner/tool_service.py` implements `ToolService(arm, host, compiler, tokenize)`.
  `call(name, arguments)` returns `content`, `status`, stable `reply_id`, and
  trusted `result`/`feedback`. Only `content` enters a provider tool message.
  `receipt()` retains the binary and final source snapshot hashes, Host work,
  tool request/reply hashes, byte/token counts, elapsed/evaluation time and
  trusted results. `close()` aborts remaining transactions and closes the Host.
* `runner/serve_tools.py` exposes this dispatcher as a JSONL service in a fresh
  temporary project. `tools/list`, `tools/call` and `close` are the accepted
  methods. It writes separate private receipts and cleans up its project.
* `runner/scheduler.py` provides `Scheduler.run(...)` and `make_schedule(...)`.
  Inputs include the frozen entry sequence, service factory, transport, prompts,
  public task texts, explicit `Limits` and API parameters. A private sink can
  persist every completed slot receipt. Schedule generation shuffles paired
  blocks and cycles randomized permutations of the three arms; the planned
  12-block pilot and 96-block formal schedules contain complete balanced cycles.
* `runner/provider_transport.py` provides `HTTPTransport(endpoint, api_key)`.
  Construction does not make a request. Each call performs one bounded POST;
  redirects and retries are disabled. Credentials and provider error bodies are
  absent from error messages and receipts. Its `receipts` contain HTTP statuses,
  and the scheduler persists each slot's sanitized HTTP statuses to its sink.

The service CLI takes `--arm --project --alva --toolchain --registry --tokenizer
--policy --receipts` and optional trusted `--assertions`. Project is a directory,
policy is a JSON file using the existing component policy, tokenizer is the
pinned tokenizer JSON, and receipts must be a new private file. For example a
JSONL invocation is `{"id":1,"method":"tools/call","params":{"name":
"open_project","arguments":{}}}`.

## Shared behavior

`open_project` opens a Host view without exposing its internally selected
function. Model-visible handles are sequential `v1`, `p1`, `r1` and `q1`; random
Host identifiers and full revision/receipt hashes remain in trusted receipts.
All arms get the identical `read_language` reference, loaded with canonical LF from
`studies/syntax-01/GRAMMAR.md` unless explicitly supplied by the controller.

Every successful open also creates an independent, counted, read-only native
transaction and pins the matching source-file snapshot in all three arms.
Native function/type/search reads use that transaction; text reads, regex search
and T1 navigation use the pinned files. Preparation can never expose its staged
candidate through exploration tools. Reads share the original view expiry and
reject concurrent source changes. A failed evaluation may reset the writer;
the next prepare internally reopens it, checks the same baseline revision and
source digest, and retains the original view handle and expiry. This adds no
model-facing workflow step or new observation. Successful publication ends the
service session; subsequent tool requests are rejected as SESSION_PUBLISHED.
The shared open feedback states `read_scope=whole_project` and the sorted
`write_modules` component policy, without exposing a function location.

T0 and T1 exact replacements create a memory-only draft, compiled to declaration
edits and passed through the same SharedHost evaluation/publication as N. N
prepares native atomic declaration edits. Every prepare first checks the view,
TTL and unchanged source snapshot. Both frontends invalidate prior proposals.
Successful feedback has the same passing check/build/test and scope fields;
publication requires the prepared proposal and reopens authority to verify it.

Preparation failures expose one common `CANDIDATE_REJECTED` envelope with
check/build/test results (or `NOT_RUN`), and no publishable proposal. Native and
text parser-specific strings are retained privately, not selectively forwarded.
This deliberately reduces parser diagnostic detail equally in both frontends;
the audit must record this choice. View expiry and concurrent-source conflicts
retain their shared specific reason. Preparation success omits semantic diff
and full test receipts from model context, equally for all arms.

All replies are bounded by 12,000 UTF-8 bytes and have plain text source bodies.
Headers contain `reply=qN`; `next` is a byte offset for `continue_reply`.
Native search has a separate `native_next` result offset for `search_functions`.
Native search signatures are printed verbatim rather than in JSON strings.
Its name/text modes both use the existing AIR word/text-value search; they are
not two distinct compiler capabilities. Caller/type-user modes use the existing
native impact query. T1 uses the compiler AST Navigation implementation.

`reply_tokens` counts the exact model-visible content using the supplied pinned
tokenizer with special tokens disabled. `code_tokens` counts returned code or signature fragments, excluding
reply/location headers. Regex workers return exact source ranges during the
same deadline-bound search, and native signature ranges are tracked during
rendering. Pagination intersects those ranges with the actual returned bytes;
separate fragments are joined with LF for source-only tokenization. Language
reference tokens are included in reply totals and are not counted as source.

The scheduler records reported input, cached input, output, reasoning and total
tokens separately; it never adds reasoning twice or infers missing categories.
It retains usage of failed slots and enforces limits between requests and tool
observations. Setup and teardown are separate. The common Host's isolated
evaluation time is recorded and excluded from active time for every arm; all
other tool/session work remains active. Missing usage, malformed provider
responses, uncertain publication, and infrastructure exceptions are UNKNOWN.
The first such fault stops further slot construction. HTTP quota errors are
UNKNOWN with no retry. A confirmed terminated timeout is FAIL and retains its
usage; a provider/socket timeout with unconfirmed server termination is UNKNOWN
and stops scheduling. Disposable regex-worker timeouts are confirmed local FAIL.

## Zero-model replay and verification

Run the local suite from the workspace with alva-core on PYTHONPATH:

```powershell
$env:PYTHONPATH='%USERPROFILE%/Desktop/alva/alva-core'
python -B -m unittest discover -s alva-research/studies/scale-01/runner
```

On 2026-11-22 this command passed **24 tests**, including the original seven,
schema boundaries, shared literal reference pagination, stable handles, stale
source/TTL rejection, equal diagnostic envelopes, source-only token accounting,
first-fault scheduling, usage retention, and real loopback HTTP quota, HTTP 500,
malformed JSON, successful usage and socket-timeout injection. Loopback servers
are synthetic; these tests do not call a model or contact a provider endpoint.
The added state tests cover exploration after a passing staged proposal, reads
after a failed-evaluation writer reset, writer restoration with unchanged TTL,
shared concurrent-source/expiry feedback and terminal publication behavior.

`runner/run_service_witnesses.py` replays sealed references through the public
dispatcher and schema. Required flags match `qualify_scales.py` plus
`--tokenizer TOKENIZER_JSON`. `--sizes S1 S2 S3 S4` selects scales and optional
`--tasks ID ...` selects the registered 15-task set for 180 slots; default is all
18 tasks for 216 slots. It records prepare/publish and actual evaluator receipts,
checks the expected AIR revision after real publication and stops at the first
failure. This is an interface/engineering witness, not a WP5 navigation path.

`runner/fault_probe.py --project PUBLIC_S1 --alva ALVA --toolchain TOOLCHAIN
--registry REGISTRY --tokenizer TOKENIZER_JSON --output NEW_JSON` exercises the
real Host on public S1 without opening a task archive. It injects malformed
compact syntax, semantic invalidity, out-of-scope additions, expired views and
concurrent source changes for every arm. It compares model-visible feedback
byte-for-byte, attempts forbidden publication, and checks that the complete
project snapshot remains unchanged. The probe requires the formal Linux SDK;
the integrating controller reported **15/15 real Linux probes passing** on
2026-11-22. The 180-slot service matrix is running under that controller; its
completion and retained receipt summary remain integration acceptance work.

`runner/state_probe.py` takes the same public-corpus arguments as fault_probe.
It adds one independent public helper, prepares it, confirms exploration still
reads the baseline, rejects a malformed replacement and publication of the old
proposal, prepares again with the original view and expiry, publishes, and
confirms publication terminates the service. Two actual successful isolated
evaluations per arm are expected. This real probe must pass before the final
service witness matrix; earlier partial engineering runs remain separate.

`runner/stale_revision_probe.py` also takes the same public-corpus arguments.
After preparing a passing candidate, it uses a separate trusted native process
to publish another helper to AIR while source files remain byte-identical.
The original proposal must receive a known PUBLISH_REJECTED conflict, with
identical three-arm model feedback and the external authoritative revision and
complete project snapshot preserved. An uncertain publication is recorded as
UNKNOWN and fails this probe. This tests a true stale AIR revision independently
of TTL expiry and concurrent source-file changes.

Prompt authoring and prompt/schema token inventory are separate deliverables in
`runner/prompts/`. Formal model runs remain gated on the independent WP4 audit,
WP5 decision and subsequent freeze; importing these modules authorizes no call.

## Final integration evidence

The final immutable-baseline service is pinned in RUNTIME-PINS-V1.json. Linux
and Windows each passed 24 tests. FAULT-PROBES-V3.json contains 18/18 real
Host probes including deliberate behavior-test failure; STATE-PROBE-V1.json
passes all three arms with six actual successful evaluations;
STALE-REVISION-PROBE-V1.json passes all three actual AIR-head conflict probes.
The original 15-case and subsequent intermediate probe results remain versioned.
INTERFACE-TOKENS-V2.json supersedes the earlier prompt inventory; the task-blind
author documented the baseline and authorization-field semantics. The final
180-slot summary is the remaining acceptance record, separate from preliminary
56/77-slot engineering attempts. The current WP4 corpus-noise STOP is independent
of runner acceptance; no experimental provider API was called.
