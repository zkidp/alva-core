# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — PRE-RUN UNIFIED FREEZE

```text
status        : NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_FROZEN
authorization : NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_UNIFIED_FREEZE_AUTHORIZED
date          : 2026-08-25
time_utc      : 2026-08-24T21:47:33Z
                (= 2026-08-25T07:47:33+10:00 AEST; see timestamp erratum
                below)
branch        : codex/evidence-gated-task-sufficiency-00
freeze commit : 850461d (four artifacts byte-identical at this commit;
                verifier recomputes from HEAD committed bytes)
scope         : UNIFIED FREEZE ONLY — no execution, no model request
```

## Timestamp erratum (additive; no frozen artifact changed)

```text
ORIGINAL VALUE (incorrect):
  time_utc : 2026-08-25T07:47:33Z

CAUSE:
  The value was produced by PowerShell `Get-Date -Format
  "yyyy-MM-ddTHH:mm:ssZ"`, which appends a LITERAL 'Z' to the local
  wall-clock time; it does NOT convert to UTC. The execution host timezone
  is Australia/Brisbane (E. Australia Standard Time, UTC+10).

CORRECT VALUE:
  local : 2026-08-25T07:47:33+10:00 (AEST)
  UTC   : 2026-08-24T21:47:33Z

CONSISTENCY:
  The freeze commit timestamp is 2026-08-24T21:48:30Z (GitHub
  author/committer), i.e., ~1 minute after the corrected UTC verification
  time — the expected ordering (verification, then freeze commit).
  The previously recorded value (2026-08-25T07:47:33Z) was ~10 hours in
  the future relative to the commit and is superseded by this erratum.

The four frozen artifacts are NOT modified by this erratum; their
identities above remain the frozen authority.
```

## Pre-execution run-window revision record (additive, 2026-08-25)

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

Identity impact:
  MODEL-MANIFEST.md  : F424D183978DF82E680D9C81A8DF3DCC07F7F111EFEDE8468542AE6FD1837828
                       (revised; run-window START only)
  PROMPT-REGISTRY.md : AC6E267E51EEAEDB10B1A4AD3F6CB930CDC598B7C77B5C50DAC5E44CDA3F25A0
                       UNCHANGED
  ANALYSIS-PLAN.md   : C724EDA5961787EDED43E92BF6F5C81E57B5C5BD949D0D870B68AEC81AD1ABBD
                       UNCHANGED
  MODEL-DATA-CONTAMINATION-RISK-AUDIT.md
                     : 0C8E3751815954E581E465D9DACC7E90F443EA73F7C9C87481D9B26DE350049E
                       UNCHANGED

No model request is authorized by this revision; dispatch remains gated
by the separate execution authorization.
```

## Frozen artifacts (committed-bytes SHA-256, mechanically recomputed)

```text
MODEL-MANIFEST.md
  F424D183978DF82E680D9C81A8DF3DCC07F7F111EFEDE8468542AE6FD1837828
  (REVISED by the pre-execution run-window revision record below;
   all other artifact identities unchanged)

PROMPT-REGISTRY.md
  AC6E267E51EEAEDB10B1A4AD3F6CB930CDC598B7C77B5C50DAC5E44CDA3F25A0

ANALYSIS-PLAN.md
  C724EDA5961787EDED43E92BF6F5C81E57B5C5BD949D0D870B68AEC81AD1ABBD

MODEL-DATA-CONTAMINATION-RISK-AUDIT.md
  0C8E3751815954E581E465D9DACC7E90F443EA73F7C9C87481D9B26DE350049E
```

All four identities were mechanically recomputed by
`verify_00a_pre_run_freeze.py` from committed bytes (`git show HEAD:<path>`);
the verifier is fail-closed and does not trust the strings above.

## Verifier result (fail-closed, PASS)

```text
verify_00a_pre_run_freeze.py committed SHA-256 :
  F576DDE2F13F809937C4AD3C5FF01DFCF2DCBBF02CD0E11A8C3A2FE2E50B60C4
  (run-window pre-execution revision sync; verifier now also checks the
   revised run-window identity)

checks (all PASS):
  1. four pre-run artifacts: committed SHA == frozen pins .... 4/4
  2. C1-C4 canonical prompt SHA (recomputed from committed registry
     markers + USER_TEMPLATE) ............................... 4/4
     C1 CBABE4448F96CC9928F89E55CFB4B25A88FDF20F8837A1053914DCB1742C16AD
     C2 72787141BE4B8ABCFFDAED42D50C8D94CAA233CB7E23E22B635D7C019E8758EB
     C3 A071AE4F6588B3FBDC44BC0918B1EC4DA502709EC5C2F39E252576A1CD30F290
     C4 AEB2A426AC42FC3DA601736DFB30B7EED353A969204A45B22E09D2F4C96E1945
  3. Dataset A frozen identities unchanged .................. PASS
     FINAL-GOLD-MANIFEST.json
       1957F9E0437E822DFB93B8F9A98B1DEC2EE8DFF179D38C35120DD158DC7838AA
     FINAL-GOLD-HASHES.sha256
       19C534F7B6CB348AE4958329989C71DAC1DDDE35DE5C1857C16D22D02E961DDC
     n=90; A=26 B=57 C=7 D=0; valid obligations=102 ........ PASS
  4. planned execution identity: 90 tasks x 3 models x
     4 conditions x 3 runs = 3240 runs ...................... PASS
  5. model-set + DeepSeek versioning constants present in
     committed MODEL-MANIFEST ................................ PASS
  5b. run-window identity: 2026-08-24T22:15:00Z ..
      2026-09-05T23:59:59Z (START revised; END unchanged) .. PASS
  6. no model-output artifacts:
     6a. committed Git-tree scan ............................ PASS
     6b. working-tree/untracked filesystem scan ............ PASS

PRE-RUN-00A-FREEZE-VERIFY=PASS
```

Note on check 6: the scan covers the public repository packet tree only.
It cannot prove that no network request ever originated from this
machine; it verifies that no model-output artifact exists in the formal
experiment artifact tree. The runner in the private execution directory
has not been executed.

## Frozen model set and versioning state

```text
M1 = gpt-5.6-sol
M2 = gpt-5.6-luna
M3 = deepseek-v4-flash

M3 documented backend at freeze = DeepSeek-V4-Flash-0731
M3 versioning exception        = ACTIVE
  (deepseek-v4-flash is a provider serving slug; no versioned -0731 API
   slug exists; no backend-immutability claim; official sources re-checked
   before the first M3 run and at the end of the window;
   HOLD_M3_MODEL_VERSION_CHANGED on documented backend-version change)
```

## Provider identity re-verification (at freeze, 2026-08-25 07:47 AEST
## = 2026-08-24 21:47 UTC; see timestamp erratum)

```text
DeepSeek (api-docs.deepseek.com):
  - /updates/ changelog: entry "Date: 2026-07-31 / DeepSeek-V4-Flash
    Update" PRESENT; "DeepSeek-V4-Flash-0731" PRESENT; "set the model
    name to deepseek-v4-flash to use the latest version" PRESENT.
  - /api/list-models/ example response lists ONLY:
      deepseek-v4-flash, deepseek-v4-pro
    (no versioned slug; confirms VERSIONING EXCEPTION).
  - Models & Pricing (per protocol-owner review, 2026-08-25):
      1M context, 384K max output, Responses API supported.
  Sources: https://api-docs.deepseek.com/updates/ ,
           https://api-docs.deepseek.com/api/list-models/ ,
           https://api-docs.deepseek.com/quick_start/pricing/

OpenAI (developers.openai.com, re-checked via official model pages):
  - gpt-5.6-sol: 1,050,000 context; 128,000 max output; knowledge
    cutoff 2026-02-16; Responses API; reasoning token support.
  - gpt-5.6-luna: 1,050,000 context; 128,000 max output; knowledge
    cutoff 2026-02-16; Responses API; cost-sensitive/high-volume tier.
  - Pricing is informational (not a locked parameter): model pages
    currently list Sol ~$4/$20 and Luna ~$0.20/$1.20 per MTok; a 2026-08-22
    price-adjustment report exists, so pricing is NOT frozen and may be
    re-read at report time.
  Sources: https://developers.openai.com/api/docs/models/gpt-5.6-sol ,
           https://developers.openai.com/api/docs/models/gpt-5.6-luna
```

## Stage boundary after this freeze

```text
four pre-run artifact freeze  : COMPLETE / FROZEN (this record)
runner freeze / execution packet : NOT YET REVIEWED
first model output            : NOT AUTHORIZED
W001 test request             : NOT AUTHORIZED
full model runs               : NOT AUTHORIZED

Dataset A changes             : PROHIBITED
Dataset B reopening           : PROHIBITED
B2 drafting                   : NOT AUTHORIZED
```

Once frozen, the four artifacts are immutable for this execution. Any
change requires protocol-owner authorization and a new frozen revision.
