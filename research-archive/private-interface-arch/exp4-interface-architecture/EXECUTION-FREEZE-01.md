# E4 interface-architecture — Execution Freeze 01

> Date: 2026-08-29 · Status: **EXECUTION_AUTHORIZED**
> Authorization chain: HARNESS-FROZEN (`HARNESS-FREEZE-01.md`) → SMOKE PASS
> (one real Luna call, TEXT arm, `response_model == gpt-5.6-luna`, no drift)
> → explicit user authorization to start the 96-run evaluated execution
> (2026-08-29).

## 1. Smoke evidence

```text
server output dir        : $HOME/e4-interface-architecture/smoke/
smoke-01.json SHA-256    : 709cba4ea2dedfc81c01ef89ee16b473af84fdb7edff9027ad6d19866f0bea3a
fingerprint.json SHA-256 : e4c513df08038859505101f25f9645c6dd49e45af0bb188994048eef1847f82d
telemetry.jsonl SHA-256  : 18982536ac935880ed50a29fd808c7d1b64b88a6a982f0c27d10956bee7ef150
smoke status             : PASS (termination=final, final_text=OK, telemetry_lines=1)
usage (smoke call)       : input 293 / output 5 / total 298 tokens
key handling             : OPENAI_API_KEY injected via SSH stdin only; never on
                           disk, never in logs/results; result files scanned
                           for `sk-` (no match)
```

## 2. Pinned execution environment

```text
alva-core branch                 : codex/e4-interface-architecture-luna
core execution commit            : 0a4c1b535528146d77002874cb6cca057cc653e0
formal_luna_runner.py SHA-256    : 113326FD5ABD8DCAE8D60E2F0F6A7B738814F29948F4645A6A07159B3259DEA0
test_formal_luna_runner.py SHA   : 188730B424B9D3B39ACB6A1FF39B9EC9A2189D0A87CCA9C8112B8A0F7D4769E1
linux binary SHA-256             : eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23
alva_core_source_commit          : a2aff35ace5b853b4ba8a7190ffc708833c5faeb
OCI manifest digest              : ghcr.io/zkidp/alva-e3@sha256:d0417b290ffa25694bcdf57cbf18bb3bc74b616b158427b70e4c6e004a3be79f
binary-backed rehearsal          : E4-BINARY-REHEARSAL-12x4.json (SHA 95c20d8f..., 48/48 PASS, model_calls=0)
model / protocol                 : gpt-5.6-luna / openai-responses-function-loop-v1
reasoning_effort                 : high
max_output_tokens                : 16384
request_timeout_s                : 180
parallel_tool_calls              : false
max_tool_steps                   : 32 (matches the 12x4 binary rehearsal)
```

Host-side execution note: cells run on the experiment server with the exact
pinned Linux binary (the same binary used for the frozen binary-backed
rehearsal and smoke). The pinned OCI digest identifies the container build
from which that binary derives; the frozen evidence chain is host-binary
based, so host-side execution is the pre-registered execution path.

## 3. Frozen schedule (96 cells)

```text
12 tasks (A01..A12R, sorted) x 4 arms x 2 reps = 96
arm order: TEXT, TEXT_VERIFY, HYBRID, FULL_ALVA
rep order: 1, 2
task-major ordering: all 8 cells of A01, then A02, ... A12R
```

No early stopping. No outcome-based selection of tasks, arms, reps, or
metrics. Every cell runs to terminal state regardless of verifier result;
a cell-level harness failure is recorded as `HARNESS_FAILURE` evidence and
the schedule continues.

## 4. Frozen per-run inputs and artifacts

| artifact | SHA-256 |
|---|---|
| `TASK-STATEMENTS.json` | `2B11BB95C0E4267215C03638D86B5772B95171DAE2C82A142F2C7B9CC693F7E7` |
| `PROMPT-REGISTRY.json` | `8EC8C78C4FF64554667009CDEEC9049EE26EFBF10F85790DA3CC306FA6517662` |
| `MODEL-MANIFEST.json` | `FE5697988EF79C2399A2B9B7A3F20C97E3CAE212772CB08F99014A1F97F66482` |
| `ARM-DEFINITIONS.json` | `43F663F2AD8DE916BA31ED0AFE18B7FDB00B3F360B394052A8827368979C0071` |
| `TOOLS-TEXT.json` | `08F5D436ED9AB748D64C73638B38A7E32A1E186F52FB2C7BEF4CA520C640539B` |
| `TOOLS-TEXT_VERIFY.json` | `32E2C63B7D718ED27120E430D2449CD6FB7FB1F87DE243DE57ED5AB5D30ED274` |
| `TOOLS-HYBRID.json` | `AAE3A3F123B1CAE5755E6540688DD524EAD4102E789E5E14F699D8D6DA9350AA` |
| `TOOLS-FULL_ALVA.json` | `223B0214953B8DC470DE22769B6E5E13A68D0A1161B5075ACF11C11295DFA136` |
| `SCHEMA-MANIFEST.json` | `FFEF2177BA6413624EB06E252F7F50AB6E1B68C4CED3DC5A50F61B318FB3F82B` |
| `EXPERIMENT-A-PLAN.md` | `EC8CE65DCE000256025E14F09AC1CD6A79067F48A027D3AD8A17F544CF72A610` |
| `HARNESS-CHANGES.md` | `0277F0CAD04F21CA8BD30211BAB218591C2348321D0A785D30A53259BCE7DAC2` |
| `TASK-SUBSTITUTION-AMENDMENT-01.md` | `B07B59E218FD45BC5DC48BDCE6D30CC8CBEDDC7A0779E182A2760C62FAF4C71C` |

Task statements were extracted mechanically from `TASK-CARDS.md` by
`extract_task_statements.py` (SHA `3DE183AA6926F5524B476CEE547CB3A447E69F02D4F503D3567731FA014C63BE`);
the extraction script and its JSON output are committed in this repo.

### Erratum 01 (pre-launch, no protocol change)

The initial runner commit `8a6616e` parsed `TASK-STATEMENTS.json` as a flat
map, but the frozen artifact is the wrapped document format (top-level
`statements` key). The runner was updated at `0a4c1b5` to accept both
formats; a unit test covers both. No schedule, arm, prompt, metric, gate,
or binary pin changed. The dry-run validation now passes.

## 5. Frozen metric derivations

Implemented inside `formal_luna_runner.py::derive_metrics`; definitions
match `EXPERIMENT-A-PLAN.md` section Metrics:

```text
correctness               hidden-verifier pass/fail on final state
total_prompt_tokens       sum of usage.input_tokens (with cached/cache_write split)
completion_tokens         sum of usage.output_tokens (with reasoning split)
wall_seconds              start -> terminal (monotonic)
api_turns                 number of model round-trips (telemetry lines)
failure_repair_burden     failed calls + check_project failures
first_change_latency      cumulative prompt+completion tokens to the first
                          successful mutation call (serial relay: ordinal k
                          maps to the k-th telemetry line)
semantic_adoption         HYBRID: affordance calls; TEXT_VERIFY: control-plane
                          inspect/check calls; TEXT: 0 by construction
raw_tool_call_count       descriptive only
tool_selection_failures   E_UNKNOWN_TOOL calls
argument_binding_failures mechanical classifier on error codes
edit_payload_bytes        write content + patch diff bytes
patch_lines               lines in apply_patch diffs
static_tool_schema_bytes / tokens_est (bytes/4 heuristic; descriptive tax)
dynamic_conversation_tokens = total_prompt - static schema tokens
```

## 6. Per-cell evidence

Under the run output directory, per cell:

```text
cells/<task>-<arm>-r<rep>.json        raw trajectory, termination, verifier,
                                      metrics, input hashes, telemetry copy
telemetry/<cell>.jsonl                relay telemetry (no key material)
fingerprint/<cell>.json               response-model fingerprint (drift gate)
state.json                            schedule progress / resume checkpoint
summary.json                          completion manifest (written at end)
```

## 7. Launch command (server)

```bash
cd $HOME/e4-interface-architecture/alva-core/tests/e4/runner
OPENAI_API_KEY=<env-only> nohup python3 formal_luna_runner.py \
  --tasks $HOME/e4-interface-architecture/task-inputs/exp4-interface-architecture/tasks/authoring \
  --alva $HOME/e4-interface-architecture/alva-e4-linux \
  --statements $HOME/e4-interface-architecture/formal/TASK-STATEMENTS.json \
  --prompt-registry $HOME/e4-interface-architecture/formal/PROMPT-REGISTRY.json \
  --out $HOME/e4-interface-architecture/formal/run-01 \
  > $HOME/e4-interface-architecture/formal/run-01/run.log 2>&1 &
echo $! > $HOME/e4-interface-architecture/formal/run-01/run.pid
```

The key is supplied to the launching shell via SSH stdin (`read -r
OPENAI_API_KEY && export OPENAI_API_KEY`) and never written to disk.

## 8. No-change declaration

```text
compiler/core capability modified : NO (execution driver is harness-only;
                                     CANONICALIZATION-FIX-01 predates at a2aff35)
gold/solution material read        : NO
protocol / gate / metric changed   : NO
credentials in repo/logs/results   : NO
```
