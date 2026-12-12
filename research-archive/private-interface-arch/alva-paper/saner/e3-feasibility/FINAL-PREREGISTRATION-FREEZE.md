# E3 final preregistration freeze (FROZEN v3)

Status: **FROZEN v3 (2026-08-28, after RELAY-FIX-01 defect hold +
re-freeze).** All configuration pins are fixed; no valid model outcome has
been produced or reviewed. Final prereg hash
`7e8c3941a8c7ea417e0d4f50b27a7504d17327e4dcea9491edb3741aefb6d28b`
computed from LF-canonical committed bytes (`git show`) over, in order:
`experiment3-preregistration.md` (v2.4) + `D-AMENDMENT-01.md` +
`C1-FREEZE-MANIFEST.md` + `CHURN-CLASSIFIER.md` + `EXECUTION-FREEZE.json` +
`execution-schedule.json` + `MANIFEST-INDEX.json` (each file's committed
bytes followed by one LF; see "Hash algorithms" below).

Hash history: `62964baa...` (pre-FINAL-EXECUTION-FIX, stale binary SHA and
CRLF index/schedule) superseded by `4aead71a...` (FINAL-EXECUTION-FIX +
LF-canonical re-freeze at alva-core `4812115`), superseded by this hash
`7e8c3941...` after RELAY-FIX-01 (see below).

## RELAY-FIX-01 closure (defect hold, 2026-08-28)

First execution attempt (alva-core `4812115`) was HOLD by defect rule:
5 of the first 6 slots ended RUNNER_CRASH with
`HTTP 400 "An assistant message with 'tool_calls' must be followed by tool
messages responding to each 'tool_call_id'. (insufficient tool messages
following tool_calls message)"`.

Root cause: `deepseek_relay.py` echoed the raw assistant message (with ALL
tool_calls from the model response) back to the API but only appended one
tool response, so any response carrying more than one tool_call produced an
invalid message sequence. The frozen protocol is `parallel_tool_calls=False`,
so the correct semantics is serialized execution.

Fix (RELAY-FIX-01, alva-core `cdb55a5`): the relay now returns only the
first tool_call and re-sends an assistant message carrying exactly that one
tool_call (content, reasoning_content, tool_calls=[first]); extra tool_calls
from the same response are surfaced in the next loop turn. Unit-tested
locally (multi-call serialization, single-call path, final path, message
sequence validity). No experimental design, task, verifier, classifier,
schedule, model identity, or analysis method changed.

Execution decision: all 96 slots are restarted from slot 1 with the fixed
relay under the same frozen schedule, so the entire run set shares one
protocol version. Pre-fix artifacts are archived on the server
(`/root/e3-run/out-defect-hold-*`) as evidence; the DeepSeek fingerprint
baseline (`FINGERPRINT.json`, established on the first pre-fix response) is
retained because the fix does not change the model alias, fingerprint, or
request semantics otherwise.

## Frozen components

| component | reference |
|---|---|
| Pre-registered design v2.4 | `experiment3-preregistration.md` (A1/A2/B, SESOI mean-only, zero-window rule, 96 runs) |
| Design amendment | `D-AMENDMENT-01.md` (full 24-task pool) |
| Churn classifier v1 | `CHURN-CLASSIFIER.md` + `scripts/churn_classifier.py` |
| Intervention | gated `migrate_signature` = parameter-addition signature migration (Rust source unchanged since `338b584e`, pinned as `alva_source_sha` in EXECUTION-FREEZE.json) |
| Task suite | ALL 24 qualified candidates (M01-M12, N01-N12), C1-hash-frozen |
| Verifier v1.1 | `alva-core/tests/e3/qualify/hidden_verifier.py` (13 typed predicates + untouched gate) |
| Qualification harness | `alva-core/tests/e3/qualify/qualify_candidate.py` |
| C1 freeze manifest | `C1-FREEZE-MANIFEST.md` (24 manifests + 24 fixture trees + record + tool hashes, LF-canonical) |
| Formal runner | `alva-core/tests/e3/runner/` @ freeze-record commit **`cdb55a5`** (relay/transport split, `run_dir` order fix, formal measurements + arm-blind verifier + provenance bound to the frozen in-container Linux binary, RELAY-FIX-01) |
| Execution freeze | `alva-core/tests/e3/runner/EXECUTION-FREEZE.json` @ freeze-record commit **`cdb55a5`**; runner fail-closed on: source-commit ancestry, runner file-content hash, per-run manifest SHA, MANIFEST-INDEX hash; container transport additionally asserts container digest, in-container alva binary SHA, and `alva --version`; host transport asserts the host (rehearsal) binary SHA |
| Run manifests | 96 generated (`run-manifests/`, host-side; no solution material) -> `MANIFEST-INDEX.json` SHA-256 `a91d40bcdfa4afd2401bfd4ef931c4d87c6ed1af2e4ac45717a46d9b65016bdd` |
| Execution schedule | `execution-schedule.json` seed `20260827` (96 slots, arms/groups interleaved; first 12 arms `HHHLHLLLLLHL`) SHA-256 `76866f38c93f96fef58d83ade61f29c538e7e3b3f6f7f54c409a8dab6c2192bb` |

## Final task IDs

```text
MATCHED: M01 M02 M03 M04 M05 M06 M07 M08 M09 M10 M11 M12
NEUTRAL: N01 N02 N03 N04 N05 N06 N07 N08 N09 N10 N11 N12
```

## FINAL-EXECUTION-FIX closure (2026-08-28, retained from v2)

1. `EXECUTION-FREEZE.json` `alva_binary_sha256` corrected to the real
   in-container Linux binary `512e4e13...` (was stale `3e912140...`).
2. `run_dir` created before the container/deepseek branch
   (UnboundLocalError fixed).
3. relay (`deepseek|scripted`) and transport (`host|container`) split;
   formal measurements (final-state, reachable), arm-blind verifier, and
   provenance now all bind to the frozen in-container Linux binary; the
   host binary is recorded only as `rehearsal_host_binary_sha256`.
4. LF-canonical freeze hashes: per-manifest SHAs + `MANIFEST-INDEX`
   (`a91d40bc...`) + `execution-schedule` (`76866f38...`, same slot order
   `HHHLHLLLLLHL`, seed `20260827`) recomputed from committed bytes.
5. C1 tool/record hashes updated to LF-canonical committed bytes
   (verifier `7fa21fa5...`, harness `b934f271...`, record `be55da44...`).

## Model / relay pinned (2026-08-27)

```text
provider               deepseek
model_identifier       deepseek-v4-pro / DeepSeek-V4-Pro-0813
reasoning_settings     thinking=enabled, reasoning_effort=high,
                       temperature=OMITTED (thinking mode ignores it),
                       parallel_tool_calls=false, max_tokens=16384
relay_protocol_version e3-deepseek-chatcompletions-thinking-toolloop-v1
                       (RELAY-FIX-01: multi-tool-call responses serialized)
```

Relay guarantees: assistant `reasoning_content` from prior turns is carried
back in subsequent requests (required by DeepSeek thinking mode, else HTTP
400); temperature is never sent; tool results are matched by `tool_call_id`;
multi-tool-call responses are serialized one call per turn; per-response
telemetry records `response.model`, `system_fingerprint`, `usage.*`; the
first formal response establishes the fingerprint baseline and any
model-version or fingerprint drift across the 96 runs triggers
`HOLD_MODEL_VERSION_DRIFT` / `HOLD_MODEL_FINGERPRINT_DRIFT` (no silent
mixing). Frozen tool schemas per arm: LOW 41 / HIGH 42
(`tool_schemas_set_hash` in EXECUTION-FREEZE.json).

## Container / binary identity (locked 2026-08-28)

```text
container_digest (OCI manifest):
  ghcr.io/zkidp/alva-e3@sha256:841c5de3234a69f920014332dba2ae325c10fb8dba8bc7a64f9b48dd2a598024
alva_binary_sha256 (FORMAL, in-container Linux release):
  512e4e13d3a0da90ad39cef8278009f6402d4faf45f453cab91c3fd772bf4fb3
rehearsal_host_binary_sha256 (Windows debug, rehearsal/scripted only):
  BFBD3C69A45651B48E37758452A33A7A8C3BC377BB2F52072F5314726841FDE4
```

Image provenance: built on <server> from the final E3.Dockerfile
(rockylinux:8 build stage, glibc-2.28-compatible Linux binary; root-safe
entrypoint gate; run with `--read-only --tmpfs /tmp`), pushed and pulled
via GHCR. Formal runs execute the model tool loop inside the E3 container
(`docker run --rm -i --network e3-relay-only -v <ws>:/workspace ...`); the
host ALVA binary is never the formal execution body. The arm-blind
verifier and all formal measurements use the Linux binary extracted from
the image.

## Final mechanical gates (Linux/container path)

```text
GP01-GP08 golden suite (Linux binary 512e4e13)       PASS
24/24 qualification (Linux binary)                   PASS
container entrypoint isolation gate                  PASS (root-safe,
                                                      --read-only,
                                                      --tmpfs /tmp)
96/96 rehearsal via CONTAINER transport              PASS (docker run per
                                                      slot)
4 scripted formal-path slots (M04/N04 x LOW/HIGH)    PASS at 4812115;
                                                      re-run at cdb55a5
                                                      (scripted relay does
                                                      not exercise the
                                                      DeepSeek relay; done
                                                      as branch sanity)
RELAY-FIX-01 unit tests (serialization protocol)     PASS (local, no API)
forbidden-path / source purity                        unchanged Rust tree
                                                      since 338b584e
                                                      (runner-only changes
                                                      after); registry
                                                      41->42 and runtime
                                                      surface verified on
                                                      the same source
```

## Hash algorithms (reproducibility)

```text
task_manifest_set_hash   SHA-256 of MANIFEST-INDEX.json committed bytes
                         (LF) = a91d40bc...
execution_schedule_hash  SHA-256 of canonical json.dumps(schedule,
                         sort_keys=True) = 76866f38...
runner_files_sha256      concatenation (in order) of the hex SHA-256 of
                         runner_core.py + formal_runner.py +
                         deepseek_relay.py committed bytes
                         = fd93a86389f41c14f4e034f59f77aa02341658f99407f2a453ff194a212bd4b9a1c7a5d29ad2e2fc5075918d9ea81df7b60664d86d7b5864abfb6aa92bcb69c91144ca9deb4158c2c321f746274bfbab35280242a8c1edb0595c170dd44b4774
final prereg hash         SHA-256 of the concatenation, in the order
                         listed at the top of this document, of each
                         file's committed bytes (git show, LF) followed
                         by one LF byte
                         = 7e8c3941a8c7ea417e0d4f50b27a7504d17327e4dcea9491edb3741aefb6d28b
```

C1 tool/record LF hashes (committed bytes): record
`be55da4464fda57678241da0fbd293ffee9a13a03e8441bde8d20fa4c91a160b`,
verifier `7fa21fa5a5870fd882908efa3f950bb886353a1f19936dbb0307e4639e9f8135`,
harness `b934f2719c3fabb4b52bc91f7db1cc55e642dc9c65fc9ec4ed109269f46b6e7e`.

## Execution-time environment (server <server>)

```bash
export E3_EXECUTION_AUTHORIZED=1
export ALVA=/root/e3-linux/alva            # host Linux binary (rehearsal/verifier path only)
export E3_CHURN_CLASSIFIER=/root/e3-verify/alva-paper/saner/e3-feasibility/scripts/churn_classifier.py
test -n "$DEEPSEEK_API_KEY" && echo KEY_OK   # required; do not print the key
```

Run each slot from a git checkout of alva-core at `cdb55a5`
(the freeze-record-commit assertion requires HEAD == cdb55a5):

```bash
python3 tests/e3/runner/formal_runner.py \
  --run-manifest tests/e3/runner/run-manifests/<MANIFEST> \
  --out-dir <OUT> --relay deepseek --transport container \
  --freeze-manifest <e3-feasibility>/C1-FREEZE-MANIFEST.md \
  --execution-freeze tests/e3/runner/EXECUTION-FREEZE.json
```

Orchestration (see `scripts/run_formal_schedule.py` +
`EXECUTION-OPERATIONAL-RECORD.json`): concurrency fixed at 2; slot 1 runs
serially (fingerprint baseline already established and retained); slots
2..96 run in contiguous pairs with a barrier; infra-retryable slots retry
once in place; RUNNER_CRASH / NO_PROVENANCE hold. Execute the 96 slots in
the order fixed by `execution-schedule.json`; no interim outcome review and
no early stopping.
