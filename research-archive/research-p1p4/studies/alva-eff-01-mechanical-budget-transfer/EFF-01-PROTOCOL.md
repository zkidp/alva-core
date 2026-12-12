# EFF-01 Protocol

## Arms and endpoint

S0 exposes `revision`, `read`, `search`, `edit_exact`, `check`, `test`, and `finish`. S1 exposes exactly those tools plus `change_signature`. The operation is optional; no invocation-conditioned result replaces the ITT comparison.

`FINAL_CORRECT` requires check, public verifier, hidden acceptance, and regression PASS, with no unresolved treatment hole. `BF_TP` is S0 fail/S1 pass and `BP_TF` is S0 pass/S1 fail.

Positive developmental utility requires S1 correctness greater than S0, `BF_TP >= 5`, net rescue at least 3, rescues spanning at least four combined families and three archetypes, no family exceeding 25% of rescues, and no safety regression. The separately frozen strong and harm rules are evaluated only after all slots close.

## Population and execution

The pool contains six tasks from each frozen L1–L4 regime and one of each topology archetype within every regime. Seeds are the first globally unused increasing seeds from namespace 8100 that satisfy the frozen modulo archetype mapping. Each task is run once per arm with deterministic randomized pair order, fresh session, fresh checkout, no retry, replacement, trajectory transfer, or effect-based stopping.

Model is `gpt-5.6-luna`, reasoning `high`; limits are 24 provider requests, 80 model tool calls, 240,000 provider tokens, 8,192 output tokens/request, 131,072 request bytes, 1,800 seconds wall, and 180 seconds/request. Local operator work grants no extra request or provider-token budget.

## Boundaries

Raw responses are archived before parsing. Completed-response action drain, common argument validation, revision checks, stale tail-stop, and terminal scoring remain operative. Until all 48 slots close, operational inspection is restricted to archive completeness, provider health, contract hashes, infrastructure validity, and slot completion.

