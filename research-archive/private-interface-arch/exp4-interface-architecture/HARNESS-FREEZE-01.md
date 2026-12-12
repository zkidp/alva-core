# E4 interface-architecture — Harness Freeze 01

> Date: 2026-08-29 · Status: **HARNESS_FROZEN**
> This freeze satisfies purity gates 3-4 of `EXPERIMENT-A-PLAN.md` and pins
> the evidence needed for the next gate: the minimal Luna **smoke** call.
> The 96-run evaluated execution is **NOT authorized** by this freeze; it
> requires smoke PASS plus an explicit execution-freeze authorization.

## 1. Pinned evidence

```text
alva-core branch           : codex/e4-interface-architecture-luna
core freeze commit         : 5ace8eb8f537c3a8c58ec0238264a8fed1703cef
linux binary SHA-256       : eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23
alva_core_source_commit    : a2aff35ace5b853b4ba8a7190ffc708833c5faeb
binary-backed rehearsal    : tests/e4/runner/rehearsal/E4-BINARY-REHEARSAL-12x4.json
  rehearsal SHA-256        : 95c20d8f0f15b51d9cd1af340d80aabe1c2252f4c345787b874929989189d4d4
  rehearsal result         : PASS (12 tasks x 4 arms = 48 cells; model_calls = 0;
                             all_unmodified_verifier_results_identical_per_task = true)
  rehearsal claim boundary : control-path integration rehearsal; no task solution applied
runner unit tests          : 30 PASS, 1 SKIP (Windows symlink unavailable)
smoke runner unit test     : test_smoke_luna.py PASS (mock, no network)
```

## 2. Frozen artifacts and hashes

| artifact | SHA-256 |
|---|---|
| `ARM-DEFINITIONS.json` (status now `frozen`) | `43F663F2AD8DE916BA31ED0AFE18B7FDB00B3F360B394052A8827368979C0071` |
| `EXPERIMENT-A-PLAN.md` | `EC8CE65DCE000256025E14F09AC1CD6A79067F48A027D3AD8A17F544CF72A610` |
| `HARNESS-CHANGES.md` | `0277F0CAD04F21CA8BD30211BAB218591C2348321D0A785D30A53259BCE7DAC2` |
| `TASK-SUBSTITUTION-AMENDMENT-01.md` | `B07B59E218FD45BC5DC48BDCE6D30CC8CBEDDC7A0779E182A2760C62FAF4C71C` |
| `PROMPT-REGISTRY.json` | `8EC8C78C4FF64554667009CDEEC9049EE26EFBF10F85790DA3CC306FA6517662` |
| `MODEL-MANIFEST.json` | `FE5697988EF79C2399A2B9B7A3F20C97E3CAE212772CB08F99014A1F97F66482` |
| `TOOLS-TEXT.json` | `08F5D436ED9AB748D64C73638B38A7E32A1E186F52FB2C7BEF4CA520C640539B` |
| `TOOLS-TEXT_VERIFY.json` | `32E2C63B7D718ED27120E430D2449CD6FB7FB1F87DE243DE57ED5AB5D30ED274` |
| `TOOLS-HYBRID.json` | `AAE3A3F123B1CAE5755E6540688DD524EAD4102E789E5E14F699D8D6DA9350AA` |
| `TOOLS-FULL_ALVA.json` | `223B0214953B8DC470DE22769B6E5E13A68D0A1161B5075ACF11C11295DFA136` |
| `SCHEMA-MANIFEST.json` | `FFEF2177BA6413624EB06E252F7F50AB6E1B68C4CED3DC5A50F61B318FB3F82B` |

## 3. Model / provider / runtime pins

See `MODEL-MANIFEST.json`: `gpt-5.6-luna`, OpenAI Responses API,
`openai-responses-function-loop-v1`, `reasoning=high`, `max_output_tokens=16384`,
timeout 180s, container `alva-e4-harness:a2aff35`, OCI digest pinned. Key is
environment-only (`OPENAI_API_KEY`); fail-closed if unset; model drift fails
closed (`HOLD_MODEL_VERSION_DRIFT`).

## 4. Prompt registry

See `PROMPT-REGISTRY.json`: per-arm instruction prefixes rendered
deterministically from frozen `ARM-DEFINITIONS.json` (label + editing_path +
note); task statement identical across arms.

## 5. Gate facts (purity gates)

```text
Gate 1  fixtures/statements/verifiers authored + zero-model qualified   PASS
        (tasks/authoring/*/QUALIFICATION-RECORD.json)
Gate 2  round-trip / golden convergence gate                           PASS
        (tasks/authoring/*/CONVERGENCE-RECORD.json)
Gate 3  arm tool surfaces + prompt prefixes frozen                     THIS FREEZE
        (ARM-DEFINITIONS.json + TOOLS-*.json + PROMPT-REGISTRY.json;
         text-tool path allowlist enforced)
Gate 4  model/provider/settings/container/timeout/token cap pinned     THIS FREEZE
        (MODEL-MANIFEST.json)
Gate 5  no outcome-based selection; 96 runs; no early stopping         frozen in plan
```

## 6. Authorization boundary

```text
authorized next action : minimal Luna SMOKE (ONE call, TEXT arm, env-only key)
NOT authorized by this : 96-run evaluated execution; any other arm/scale call;
                         reading or uploading solution/wrong/gold material;
                         compiler/core capability changes
```

## 7. No-change declaration

```text
compiler/core capability modified : NO (this freeze adds runner/evidence only;
                                     CANONICALIZATION-FIX-01 predates it at a2aff35)
gold/solution material read        : NO
credentials in repo/logs/results   : NO
```
