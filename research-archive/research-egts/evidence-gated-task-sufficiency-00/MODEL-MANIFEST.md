# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — MODEL MANIFEST (DRAFT, REPAIR v4)

```text
status        : DRAFT — NOT FROZEN; awaiting protocol-owner review
authorization : NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_API_PIN_REPAIR_AUTHORIZED
                (narrow repair; supersedes the v3 draft state)
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
packet        : EVIDENCE-GATED-TASK-SUFFICIENCY-00A
freeze        : NOT FROZEN — no model output may exist before this file,
                PROMPT-REGISTRY.md, ANALYSIS-PLAN.md and
                MODEL-DATA-CONTAMINATION-RISK-AUDIT.md are all SHA-frozen
supersedes    : MODEL-MANIFEST.md draft v3 @ f844c74 (never frozen;
                retained in git history only)
```

## Purpose

This manifest locks, per model, the exact provider model ID / snapshot,
release/version date, API request shape, reasoning setting, context
limit, tool access, web/retrieval access, and the planned run window. It
is a DRAFT proposal for protocol-owner review. At freeze, every value
below becomes immutable for this execution.

## Binding rules (apply to every model)

```text
1. Model/snapshot identity:
   M1/M2 (gpt-5.6-sol, gpt-5.6-luna):
     immutable model/snapshot identity required. The OpenAI model pages
     list both slugs as lockable versions; the dateless slug IS the
     frozen snapshot identity. No "latest", "chat-latest", "preview", or
     other rolling alias may be used.
   M3 (deepseek-v4-flash):
     documented provider exception applies because DeepSeek does not
     expose a version-specific Responses API slug (see VERSIONING
     EXCEPTION under M3).
   If a provider retires or changes a pinned snapshot mid-window,
   execution STOPS and a protocol-owner decision is required; no silent
   substitution.
2. tool access        = DISABLED (tools OMITTED / not sent).
3. web/retrieval      = DISABLED (no web search, no retrieval, no
   grounding, no server-side browsing; web_search_options OMITTED for
   OpenAI; DeepSeek exposes no server-side retrieval).
4. High-reasoning profile (frozen intent, expressed as the exact
   Responses-API field):
   - OpenAI (Sol/Luna): reasoning = {"effort": "high"}
   - DeepSeek        : reasoning = {"effort": "high"} (enables thinking
                       mode; no separate thinking parameter is sent)
5. NO sampling-parameter forcing and NO seed forcing:
   - temperature is NOT set for any model. DeepSeek: temperature and
     top_p are OMITTED (no effect in thinking mode). OpenAI: temperature
     is NOT SET.
   - No model receives a fixed seed. Each run is an independent provider
     execution under identical frozen input and frozen parameters.
     Reproducibility is carried by the run-bundle provenance (verbatim
     response bytes + hashes), NOT by bit-determinism.
6. All calls use the pinned model ID verbatim through the provider's
   official API. No middleware or wrapper may rewrite SYSTEM_BYTES or
   USER_BYTES (see PROMPT-REGISTRY.md; transport containers may differ
   per provider, the prompt bytes must not).
7. Responses are logged verbatim and bound to the run bundle hashes
   (see ANALYSIS-PLAN.md).
8. Deterministic task/condition/run ordering: see ANALYSIS-PLAN.md
   (frozen Dataset A order W001..W090; conditions 1..4; runs 0..2).
9. Any parameter, ID, or date change after freeze requires explicit
   protocol-owner authorization.
```

## Candidate model set (approved for draft repair)

```text
M1 = gpt-5.6-sol        (OpenAI; high-capability reference)
M2 = gpt-5.6-luna       (OpenAI; materially lower-cost same-family tier)
M3 = deepseek-v4-flash  (DeepSeek; materially lower-cost cross-provider)
```

The protocol owner may still add, remove, or replace models before
freeze; after freeze the set is immutable.

### M1 — OpenAI `gpt-5.6-sol`

```text
provider         : OpenAI
model ID         : gpt-5.6-sol  (exact; dateless slug listed as a
                   lockable snapshot on the official model page)
release date     : 2026-07-09 (official: Sol/Terra/Luna launched together)
knowledge cutoff : 2026-02-16
context limit    : 1,050,000 input tokens (re-verify at freeze)
max output       : 128,000 tokens (re-verify at freeze)
reasoning        : reasoning = {"effort": "high"}
                   (Responses API field; enum none/low/medium/high/
                   xhigh/max; re-verify at freeze)
temperature      : NOT SET (no sampling-parameter forcing; rule 5)
seed             : NOT SET (no seed forcing; rule 5)

Responses request (executable API shape):
  model             = gpt-5.6-sol
  instructions      = SYSTEM_BYTES
  input             = USER_BYTES
  reasoning         = {"effort": "high"}
  max_output_tokens = 8000
  tools             = OMITTED
  web_search_options = OMITTED

run window       : 2026-08-24T22:15:00Z .. 2026-09-05T23:59:59Z (UTC),
                   proposed — all runs for every model/condition/task
                   fall inside this single window
                   (START revised from 2026-08-26T00:00:00Z by
                   NATURALISTIC_MODEL_EVALUATION_00A_RUN_WINDOW_PRE_EXECUTION_REVISION_AUTHORIZED;
                   END unchanged; see "Run window and immutability")
```

### M2 — OpenAI `gpt-5.6-luna`

```text
provider         : OpenAI
model ID         : gpt-5.6-luna  (exact; dateless slug listed as a
                   lockable snapshot on the official model page)
release date     : 2026-07-09 (official: Sol/Terra/Luna launched together)
knowledge cutoff : 2026-02-16 (same family cutoff as Sol)
context limit    : 1,050,000 input tokens (re-verify at freeze)
max output       : 128,000 tokens (re-verify at freeze)
reasoning        : reasoning = {"effort": "high"}
                   (Responses API field; same enum as Sol; re-verify at
                   freeze)
temperature      : NOT SET (no sampling-parameter forcing; rule 5)
seed             : NOT SET (no seed forcing; rule 5)

Responses request (executable API shape):
  model             = gpt-5.6-luna
  instructions      = SYSTEM_BYTES
  input             = USER_BYTES
  reasoning         = {"effort": "high"}
  max_output_tokens = 8000
  tools             = OMITTED
  web_search_options = OMITTED

run window       : same as M1 (single contiguous window)
```

### M3 — DeepSeek `deepseek-v4-flash`

```text
provider         : DeepSeek
model ID         : deepseek-v4-flash  (exact official serving slug)
model version    : DeepSeek-V4-Flash-0731 (official version string)
release date     : 2026-07-31 — official DeepSeek API changelog entry
                   "Date: 2026-07-31 / DeepSeek-V4-Flash Update: The
                   official release of the DeepSeek-V4-Flash API is now
                   in public beta" (api-docs.deepseek.com/updates/).
                   Pinned from the official changelog; NOT inferred from
                   the 0731 version suffix.
knowledge cutoff : NOT PUBLISHED — no official knowledge-cutoff pin is
                   available as of 2026-08-25; if an official pin is
                   obtained before freeze, this field is updated by an
                   additive manifest revision (no silent inference).
context limit    : 1,000,000 input tokens (1M)
max output       : 384,000 tokens (384K)
reasoning        : reasoning = {"effort": "high"}
                   (Responses API field; high enables thinking mode and
                   maps to high effort; no separate thinking parameter
                   is sent; official levels low / high / max; re-verify
                   at freeze)
temperature      : OMITTED (no effect in thinking mode; rule 5)
top_p            : OMITTED (no effect in thinking mode; rule 5)
seed             : NOT SET (no seed forcing; rule 5)

Responses request (executable API shape):
  model             = deepseek-v4-flash
  instructions      = SYSTEM_BYTES
  input             = USER_BYTES
  reasoning         = {"effort": "high"}
  max_output_tokens = 8000
  tools             = OMITTED
  base_url          = https://api.deepseek.com

VERSIONING EXCEPTION:

  DeepSeek exposes `deepseek-v4-flash` as the official Responses API
  serving slug, but does not expose a version-specific `-0731` API slug.

  At pre-run freeze:
    documented backend version = DeepSeek-V4-Flash-0731

  Therefore:
    - M3 is provider-slug pinned but not immutable-snapshot-slug pinned.
    - no claim of cryptographic/backend immutability is made.
    - official DeepSeek Models & Pricing + Change Log are captured/pinned
      at freeze.
    - re-check those official sources before the first M3 run and at the
      end of the execution window.
    - if DeepSeek documents a backend-version change during execution:
        HOLD_M3_MODEL_VERSION_CHANGED
      and no subsequent M3 run proceeds without protocol-owner review.

run window       : same as M1 (single contiguous window)
```

## Model-set rationale (approved)

```text
- one high-capability reference model
  + one materially lower-cost same-family model
  + one materially lower-cost cross-provider model

  M1 gpt-5.6-sol    : high-capability anchor
  M2 gpt-5.6-luna   : same model family, materially lower cost tier
                      (clean capability/cost axis within one family)
  M3 deepseek-v4-flash : materially lower-cost cross-provider reference

- Primary comparisons remain WITHIN MODEL across Conditions 2-4 (same
  task text, same model, only the prompt changes).
- Cross-model comparisons remain descriptive only.
- No claim is made that any selected model is the absolute most capable
  model a provider has ever released.
- Pricing (as of 2026-08-25, re-verify at freeze):
    gpt-5.6-sol    ~ $4/M input + $20/M output
    gpt-5.6-luna   ~ $0.20/M input + $1.20/M output
    deepseek-v4-flash ~ $0.14/M input + $0.28/M output (cache-miss)
  Pricing is informational context for the cost-tier axis; it is not a
  locked experimental parameter.
- No seed forcing is used anywhere (rule 5); per-run provenance, not
  bit-determinism, is the reproducibility mechanism.
```

## Run window and immutability

```text
- Proposed window: 2026-08-24T22:15:00Z .. 2026-09-05T23:59:59Z (UTC).
  Freeze records the exact window; all runs must complete inside it.
- If a provider retires or changes a pinned snapshot mid-window, or if
  any parameter value differs from the frozen manifest at call time,
  execution HOLDS; the discrepancy is recorded and reported. No silent
  substitution is permitted.
- Retry policy for transient transport failures: up to 3 automatic
  retries with exponential backoff, logged per retry. A run that
  exhausts retries is recorded as MISSING_RUN (see ANALYSIS-PLAN.md;
  MISSING_RUN is never imputed as an ACTION).
```

## Scheduling revision record (additive, 2026-08-25)

```text
authorization :
  NATURALISTIC_MODEL_EVALUATION_00A_RUN_WINDOW_PRE_EXECUTION_REVISION_AUTHORIZED

OLD window : 2026-08-26T00:00:00Z .. 2026-09-05T23:59:59Z (UTC)
NEW window : 2026-08-24T22:15:00Z .. 2026-09-05T23:59:59Z (UTC)
             (START only; END unchanged)

RATIONALE (as stated by the protocol owner):
  The original 2026-08-26T00:00:00Z start was a pre-execution scheduling
  constraint only. It is NOT a research variable, an estimand, a
  model-selection basis, or a result-dependent decision. This revision
  occurs in a state of 0 API requests / 0 model outputs, solely to allow
  execution to begin immediately after runner review + runner freeze +
  execution authorization complete.

Actual request dispatch is still gated by the separate execution
authorization; this window change does NOT by itself authorize any model
request.
```

## NOT authorized by this draft

```text
model runs / first model output       : NOT AUTHORIZED (not even a single
                                        W001 test request)
freeze of this manifest               : NOT AUTHORIZED (staged to review)
any change to Dataset A/B gold        : PROHIBITED
```
