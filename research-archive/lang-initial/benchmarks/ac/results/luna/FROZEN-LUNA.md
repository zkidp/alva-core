# alva-luna-paper-artifact — second-model external-validity experiment (draft)

> Status: **pre-registered draft**. Settings below are fixed before any Luna
> run. This file is updated with the qualification outcome and the final
> experiment identity once qualification passes; no setting is tuned to
> observed results.

## Purpose

Cross-model external-validity check: do the Alva observations (near-ceiling
correctness for structured editing, higher C-mode interaction cost than text
editing, and cost sensitivity to operation granularity) replicate with a
different model family/provider?

## Fixed settings (pre-registered)

| item | value |
|---|---|
| model | `gpt-5.6-luna` (OpenAI API) |
| reasoning | `medium` |
| provider | `openai` (API-key auth) |
| protocol | AEP `0.7-replication` (frozen, unchanged) |
| tasks / prompts / verifiers | t01--t08 frozen fixtures, unchanged |
| host | same AWS instance (ip-172-31-8-230, 1 vCPU / ~0.5 GB), serial runs |
| isolation | relay-only network to `api.openai.com`, no repo mount, 8-assertion self-test, host-side hidden verifier |
| seed | same interleaving seed `20260807` (qualification cells chosen by task, not by order) |
| runner | `host_runner.py` + `agent_entrypoint.sh` with provider parametrization (new SHA; recorded at freeze) |
| image | rebuilt `alva-ac-agent:local` (new digest; recorded at freeze) |

Deliberately unchanged: AEP protocol, task definitions, prompts, verifiers,
compiler, host sizing. Only the model/provider and the minimum plumbing to
select them change.

## Qualification (8 runs, pre-written)

Cells: t01, t04, t07, t08 x A/C, one run each.

Pass criteria (system-level only; do NOT tune tools based on task scores):

1. API/CLI stable: codex starts, no auth/provider errors;
2. Luna uses shell and AEP tools correctly (mode A edits files; mode C calls
   the gateway without model-specific tool-format incompatibility);
3. no context/tool-loop stall (each run finishes within the existing
   60-min timeout);
4. isolation self-test 8/8 PASS in every run;
5. token usage fields recorded completely (incl. cached fields).

If these hold, freeze the identity below and run the formal 8x2x3 = 48
runs. If t07/C performs poorly, that is NOT a reason to change the model or
the harness; only system-level failures (criteria 1--5) may block freezing.

## Formal run (completed 2026-08-07 22:42 UTC)

8 tasks x 2 modes x 3 runs = 48 independent serial runs, same layout as
Experiment 2, output root `/tmp/alva-luna-runs`; incremental
`formal-summary.json` (48/48, integrity audit clean). Full analysis in
`REPORT.md`.

Final headline numbers: A 24/24 pass; C 22/24 pass (failures: t06/C/0 empty
function body, t07/C/1 generation field missing); mode-C median wall 95.5 s
vs A 50.9 s; median input 0.36 M vs 0.16 M (cached share 85--95%);
protocol errors mode-C-only (median 3.5); t07 largest C/A wall ratio
(7.3x; DeepSeek 6.3x; only task >3x in both models).

Cross-model conclusion: qualitative pattern replicates across model
families; magnitudes smaller for Luna; two mode-C failures show the
structured-editing cost is not model-invariant.

## Identity (filled at freeze)

- compiler SHA-256: `9146d00e6293ba7e8b8c4e2c5a2cdf24ecd30e7a7fc649a5d9988af8c956f9f9`
  (same as Exp2)
- image digest: `sha256:79d7a86d56822e3aa26c5a27d18b4188cb007d933d629ba5dbc0c2e03604ccd3`
  (rebuilt with provider-parametrized
  entrypoint)
- runner SHA-256: host_runner.py
  `c120b9ede54d2f335fab1d4eb25ec5631417a521409c1403ab1358fcaf678f53`;
  agent_entrypoint.sh
  `b55284a889c82db6613a373b9c09c1c275194a945c8cd27e756dd663ff95b5e0`
- host: ip-172-31-8-230
- model: gpt-5.6-luna, reasoning medium
- seed: 20260807

## Qualification result (2026-08-08, 8/8 pass)

| cell | verifier | wall (s) | first check | fix | protocol err | input (M) | cached % |
|---|---|---:|---|---:|---:|---:|---:|
| t01/A | pass | 61.7 | ok | 0 | 0 | 0.18 | 89% |
| t01/C | pass | 128.2 | fail | 1 | 4 | 0.48 | 95% |
| t04/A | pass | 41.8 | ok | 1 | 0 | 0.11 | 86% |
| t04/C | pass | 137.6 | fail | 2 | 7 | 0.50 | 95% |
| t07/A | pass | 77.9 | ok | 1 | 0 | 0.24 | 92% |
| t07/C | pass | 674.6 | fail | 4 | 19 | 2.25 | 98% |
| t08/A | pass | 43.9 | ok | 0 | 0 | 0.10 | 83% |
| t08/C | pass | 96.5 | fail | 1 | 6 | 0.41 | 94% |

All system-level criteria met (API/CLI stable; shell+AEP tool use correct;
no stalls; isolation gated 8/8; usage recorded with cache fields).
Cross-model patterns already visible at n=1: C-mode first checks fail more
often than A, protocol errors are mode-C-only, and t07/C is the most
expensive cell --- the same qualitative pattern as DeepSeek-v4-flash.

**Decision: freeze this identity and run the formal 8x2x3 = 48 runs.**
No tool or protocol changes are made based on these results.

## Harness changes required for the second model (documented, not tuned to
results)

1. `agent_entrypoint.sh`: `model_provider` read from `ALVA_PROVIDER` env
   (default `deepseek`, so DeepSeek behavior is unchanged).
2. `host_runner.py`: passes `MODEL_RELAY` / `ALVA_PROVIDER` into the
   container; after the container exits, makes the workspace writable again
   and removes container-generated `out/` trees via sudo so the host-side
   verifier can rebuild without spurious permission failures.
3. Provider wiring: custom `openai-custom` provider with the Luna bearer
   token in the host `config.toml` (the built-in `openai` provider cannot be
   overridden); `gpt-5.6-luna` added to the model catalog with
   `default_reasoning_level = medium`.
4. Relay network: `ALVA_RELAY_HOST=api.openai.com` (host_network.sh was
   already env-parameterized).

These are system-level plumbing changes; the AEP protocol, tasks, prompts,
verifiers, compiler, and host sizing are unchanged.
