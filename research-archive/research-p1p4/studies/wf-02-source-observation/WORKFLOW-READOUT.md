# WF-02 — executed development comparison

## Outcome and interpretation

All 12 scheduled runs completed execution (3 tasks, two workflows, two repeats;
six prearranged pairs). **No task succeeded.** All stopped at the frozen
TOKEN_ADMISSION_CAP before any edit or impact submission. All six T+V runs
made zero observe calls. Every final source revision equals the common initial
revision; final independent builds succeeded, B1–B11 and C1–C11 passed in all
12 runs, and each new task failed its original baseline assertion.

The useful finding is limited: this exact read/search interface, full-history
continuation and admission policy did not reach implementation on these tasks.
There is no observed semantic-observation benefit, but also no evidence that
observation is ineffective or that the workflows are equivalent. Zero adoption
precludes a consumed-observation effect claim. Repetitions are not independent
new tasks; no superiority, confirmatory inference, or "full ALVA" claim follows.
Task-specific repetitions and costs are in [results/RESULTS.md](results/RESULTS.md).

## Observable events and costs

- Actual OpenAI Responses calls: 222; model `gpt-5.6-luna`, reasoning `high`.
- Provider input 1,874,340; cached subset 1,669,784; output 18,374;
  actual total **1,892,714 tokens**. No retries, unknown usage, substitutions,
  extra slots, or requests after run 12. Actual currency bill unavailable.
- 222 tool calls: revision/read/search only. 43 reads rejected with
  `INVALID_READ_RANGE`; no transport or independent-verification HOLD occurred.
  These are ordinary invalid tool arguments under the fixed pagination contract,
  not evidence of task impossibility. No intervention changed the contract.
- Delivered source envelopes: 599,818 UTF8 bytes. Diagnostic and observation
  delivery: zero. Bytes are not tokens. Final host verification was separate,
  did run, and its build/test stdout and timings are preserved.
- Sum of recorded run wall time: 465.36 seconds. Setup, provider request wall,
  per-tool host CPU/wall, and final compiler/test wall are separately available
  per run in RESULTS.json. Some phases overlap conceptually; do not add all
  wall measures to run wall again. Host child CPU subtraction has harmless
  signed floating-point residuals near 1e-15, preserved raw.
- Actual total per run was 150,916–168,020. Reconstructed next-request admission
  totals were 241,269–259,377 against the fixed 240,000 rule. Next JSON bytes
  were below the separate 131,072-byte cap. Thus the binding stop was accumulated
  usage plus conservative next-request byte/output reserve, not an actual
  240k-token consumption, model context limit, or 45-minute exhaustion.
- Impact submissions are all null and actual diffs are empty. Understanding
  accuracy/omissions cannot be scored; no retrospective impact prose was filled in.
- Ordinary source edits, transactional text edits and semantic mutations are
  independently all zero. Human assistance during each run: none.

## Preparation and actual execution path

Core preparation was pushed before Research bound it, and both were clean and
equal to their upstream refs before the first request. Core:
`368d6477222cc11f0870295f7e2175241b9d9a01`; Research preparation:
`a5fd75524b5a89293fe699f5b687c1f75bad6f5e`.
Application source always came from WF-01
`49baab047cc749b3650404fcebc24f2724e3278e`, not another run.
The compiler remained `alva 0.14.1-preview.2`, binary SHA
`4d0420313f7018e7b1784e4b0de47b6053bf1694045ea34d78f49183e7295c56`.

Actual host was the WF-01 WSL Ubuntu environment (not the LAN server).
Models called the persistent Python workbench functions through Responses.
No full MCP installation was required or assumed. Tools were versioned source
with raw hashes in EXECUTION-CONFIG.json; compiler/source authority was never
switched to AIR. T could not call observation through its schema or workbench.
The optional observation implementation imports a fresh source snapshot and
aborts its temporary read transaction, with no commit or semantic mutation.
Its live preparation tests passed; it was not exercised by the comparison models.

Before any request, an initial launch failed because WSL Git cannot parse a
Windows worktree's `C:/...` gitdir pointer. No evidence directory/slot/request
had been created. Clean Linux execution clones of the already pushed exact
commits resolved this path issue. No config/tool/task bytes changed. This was
pre-request infrastructure recovery, not a replacement model run.
The earlier bubblewrap `/etc/alternatives` compiler-linker mounting repair was
also pre-request and is retained in ENVIRONMENT.md.

Codex engineered/debugged the preparation using ordinary terminal/Python/text
editing and live ALVA CLI checks; this was **not zero-model development**.
One-time engineering effort was not fully timed and has no invented cost total.
The compiler and existing regressions supplied executable checks, but this run
does not quantify engineering time saved. The recurring read-range refusals and
history/admission interaction are observable overhead, without psychological
labels or a causal decomposition. Any future interface/budget adjustment would
be a new prospective development wave, not a correction of these outcomes.

## Validation and coverage boundaries

Before requests: live workbench 8/8; acceptance/accounting branch tests 8/8;
sandbox isolation check passed. Three baseline new-task failures and original
regression passes are in PREPARATION-CHECKS.json. Synthetic parser tests cover
normal parsing, incorrect output, missing files/executable, compile failure and
infrastructure failure, not all successful implementations of these tasks.

WF-01 config groups in this execution map exactly to C1–C11:
default/restart, reverse closure, node isolation, exact configuration bytes,
pre-promote crash, post-promote revert, new-config recovery, metadata
compatibility, dependency changes, output corruption/missing, and config read
failure. **C12 real historical-binary upgrade was not run in WF-02.** C8's
synthetic old-format checks do not substitute for C12. Original WF-01 C12 evidence
was retained and not recounted as a new pass.

Offline analysis independently reconciles raw response usage, model/arm schemas,
fresh initial histories, exact continuation/tool-response delivery, call IDs,
source hashes, fixed positions, final outcomes, byte totals and reconstructed
admission stops. Archive entries are independently hash-checked against the raw
manifest. Validation PASS means accounting/record reconciliation, **not task
success**. Confidence: share with the above development-only caveats.

## Evidence, reproduction and stop

Raw request/response/tool traces and final source remain outside Git, per repo
policy. `WF-02-EXECUTION-01.tar.gz` is provided separately; its hash and complete
file manifest are bound in results. Only regenerable Cargo caches and build
products are excluded; compiler/test evidence is retained. Private repository,
papers, historical evidence, main and releases were untouched.

To reproduce the derived reconciliation, unpack the private archive to an
appropriate private location and run (no network or model invocation):

```sh
python3 analyze_execution.py /private/wf02-execution-01 /private/derived-results \
  --archive /private/WF-02-EXECUTION-01.tar.gz
```

All 12 authorized positions are consumed. **STOP**: no additional model call,
rerun, P2-04, native kernel, batch patch, migration or release is authorized here.
